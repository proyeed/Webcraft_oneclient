# C3: Polydium leftovers (hand-over, work in progress)

Item it_b5655d3d. Everything done before this item is in the C2 hand-over:
`C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\C2-polydium-rest\HANDOVER.md` (recipes `C2-polydium-rest\recipes\040-042`, entries `C2-polydium-rest\ports\C2-entries.json`, builds `C2-r3.html` and earlier). This file covers only the C3 leftovers.

Folders: work `WC = C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-C`, builds `OUT = C:\Users\JJ\Documents\Codex\2026-12-08\con\outputs` (`C2-*.html`, diagnostic builds `C2-diag-*.html`, never handed over). Tools as in C2 (`WC\tools\c-build.py`, `c-cycle.py`, `cw.py`, `locked.py`), plus `WC\tools\lobby-diag.py <diag-tag> <DIAG_OFF|->` for one lobby bisect step (C2 build as lb2, C2_GPU=1, set `WC\lobby-pd.json`).

## Status at 22:25 (item due 22:45)

| step | state | evidence |
|---|---|---|
| 1 OneClient card black | narrowed to 5-6 Polydium buffer-mapping mixins (b3 draws, b4 does not); class not named, no port written | section 1 table |
| 2 trio '/ (Is a directory)' | **fixed** by the new 047 (`recipes\047-c3-zip-engine.json`); trio F3+T clean (c3z2) | section 2 |
| 2b quick-pack Apply Packs cast | fix in the same 047 (`__wcAs` mark); not run with 140 jars | section 2 |
| 3 in-world blank frame | not started | section 3 |
| 4 F3+T with A2's fix | trio clean on the A2 build; full 140-jar not run | section 4 |
| 5 final 140-jar run | not run; command and inputs in section 5 | section 5 |

## 1. OneClient card black while Polydium runs

Baseline from C2: ctl1 (no Polydium) and lb1 (Polydium dropped at construction) draw the card; lb2 and r3 (Polydium running) are black.

First suspect, read before bisecting: `MixinSkipFirstMainClear` (GameRenderer.render). On desktop it skips the main colour/depth clear once a level exists (`minecraft.level != null` and the game advances time), because the 26.2 level renderer clears the main target again; Iris packs are the only exception (`MainClearCompat.worldClearReplaced()`). PolyPlus's lobby is a ClientLevel scene, so the lobby frame takes that branch.

| step | DIAG_OFF | result |
|---|---|---|
| diag-lb-d1 (20:00, lb2 base) | MixinSkipFirstMainClear | still black (`OUT\C2-diag-lb-d1-lobby-pd-s2-lobby.png`, 3499 bytes; build kept 66 v29 entries = the 65 non-Polydium ones + this switch-off). Not the cause. |
| c3a (20:16) | - (no diag) | **still black** (`OUT\C2-c3a-lobby-pd-s2-lobby.png`, 3499 bytes), so the OneClient task's newer set does not change it. Base for the next steps. |
| diag-b1 (20:56-21:07, c3a base) | 45 render-path, GL-buffer and staging mixins (list in the b1 command, `WC\tools\lobby-diag.py diag-b1 ...`) | **UI draws** (`OUT\C2-diag-b1-lobby-pd-lobby.png`: OneClient splash with progress bar), Polydium running (9 records, 6 active / 3 partial, no construction failure). The cause is in this group. |
| diag-b3 (21:37-21:51): **UI draws** (`OUT\C2-diag-b3-lobby-pd-s3-lobby.png`, OneClient splash), Polydium running (9 records); kept 71 = 65 + these 6. **The cause is one of these 6.** |
| diag-b4 (22:07-22:20) | opengl/MixinGlBufferNoUnmapFlush only | **still black** (`OUT\C2-diag-b4-lobby-pd-s2-lobby.png`, 3499 bytes), Polydium running (9 records); kept 66 = 65 + 1. So NoUnmapFlush alone is not the cause; the cause is in the other 5 of b3 (opengl/MixinGlBufferMapFlags, opengl/MixinGlBufferStorageCoherent, vulkan/MixinMappableRingBufferPersistentMap, vulkan/MixinDynamicGpuDataPersistentWrite, vulkan/MixinStagedPoolMappable), alone or together with NoUnmapFlush. Next step: b5 = MapFlags + StorageCoherent + NoUnmapFlush off (the GL map-flag trio), else the three persistent-write mixins. |
| (b3 list) | opengl/MixinGlBufferMapFlags, opengl/MixinGlBufferNoUnmapFlush, opengl/MixinGlBufferStorageCoherent, vulkan/MixinMappableRingBufferPersistentMap, vulkan/MixinDynamicGpuDataPersistentWrite, vulkan/MixinStagedPoolMappable | picked by reading: `MixinGlBufferNoUnmapFlush` cancels every `DirectStateAccess.flushMappedBufferRange` (HEAD, cancellable), which is only safe when `MixinGlBufferMapFlags`/`MixinGlBufferStorageCoherent` made the mapping coherent on a desktop driver |
| diag-b2 (21:15-21:31): **black**, Polydium running (9 records); kept 84 v29 entries = 65 + these 19 | the render-state half (19): RenderTypeEquality, RenderTypeTextures(+Version), TransformEquality, TransformDirectWrite, DefaultTextureMatrix, GuiTextureSetupReuse, GuiGlyphMatrixReuse, GuiIntersectionIndexed, ProjectionUploadSkip, GlobalSettingsUniformRing, BatchPipelineSort, EmptyFeaturePhase(+Frame), SkyFarPlane, DeferredSky, OcclusionDepthCapture, LevelProjectionRing(+Owner) | | same as lb2 but on the OneClient task's current set: `webcraft-A2\ports` in place of A's 25, its new stand-in jar `webcraft-A\standins\webcraft-awt-standins.jar`, recipe `080-A2-collections-sequenced.json`, plus B5 entries and zip recipes |

## 2. Trio '/ (Is a directory)'

**Correction to C2's Step 5:** C2 said Polydium's ZipPackIndex is never reached before the failure (no `[C2-zip]` line). That was wrong. Both the diagnostic run (`WC\logs\C2-diag-z1-trio-s2.log` line 179) and the plain r2 trio (`WC\logs\C2-r2-trio-s2.log` line 180) log, just before the error: `The engine has no java.util.zip.ZipFile.getName()Ljava/lang/String; for mods (asked by org/polyfrost/polydium/client/perf/ZipPackIndex.<init>)`. So `ZipPackIndex.<init>` is reached, and the diagnostic class never printed only because its first log line asked `getName()` too.

Polydium's own `ZipPackIndex.<init>` never calls `ZipFile.getName()`; it calls `entries()`. The `getName()` lookup "asked by ZipPackIndex.<init>" is the B4 zip view inside `entries()` (`b4-zip-engine-path` reads an engine ZipFile's path through `getName()`), resolved for a mod caller, where that member is not exposed. B4 checked the view with vanilla `FilePackResources` as the caller; Polydium's `MixinZipPackIndex` moves the `entries()` call into a mod class. Repro for the partly-working-mods task: `C3-polydium-leftovers\repro-zip-engine-getname.md`. Recipes 030-b3-hooks.json and 047 are read-only for me.

**Correction (20:10) and ownership:** the conductor handed 047 to me at 7:47 PM. Reading the translator shows the "for mods" wording misled me: the line comes from `t._engine.lacks(n, ...)`, which fires for any caller when the engine table has no such member. Webcraft's engine does not provide `ZipFile.getName()` at all, so B4's `b4-zip-engine-path` (`t.invokeVirtual(z,"getName",...)`) never had a path for an engine-opened ZipFile, whoever calls `entries()`. The repro file's "mod caller" reading is wrong on that point.

**Fix, new 047 (`WC\recipes-c3\047-c3-zip-engine.json`, replaces B4's 047):**
- `c3-zip-engine-receiver` and `c3-zip-engine-entry`: unchanged from B4.
- `c3-zip-engine-path` (new, replaces `b4-zip-engine-path`): the path is read inside the engine. Webcraft's 26.3 `FilePackResources$SharedZipFileAccess` keeps `private final File file` and opens `new ZipFile(this.file)` in `getOrCreateZipFile()` (javap of `WC\engine-classes\port\...\FilePackResources$SharedZipFileAccess.class`). When interpreted code calls that engine method (vanilla `FilePackResources.listResources` does at bytecode 4, before `ZipFile.entries()` at 17), the returned ZipFile is tagged with the holder's own `file` field as `__wcZipArg`, which B3's view already reads first. No `getName()` lookup, nothing added for mods. Logs once `[C3-zip] engine ZipFile tagged with its SharedZipFileAccess.file`, or a warning if the field cannot be read.
- Anchor check on v30's translator: the path anchor is found once; the receiver/entry anchors appear only after B3's `b3-zip-view-methods` (as in B4's).
- quick-pack (conductor 8:24 PM, A2's "Apply Packs" crash `ClassCastException web/engine/Other$682 cannot be cast to java/util/zip/ZipFile`): quick-pack gets the engine ZipFile through its invoker `SharedZipFileAccessAccessor.invokeGetOrCreateZipFile()` (`FileResourcesSupplierMixin`) and passes it to `QuickPack.initializeFileTrees(ZipFile, ...)`. The same hook now also marks the returned engine object `__wcAs = "java/util/zip/ZipFile"`, which B3's `b3-zip-instanceof` reads, so the cast holds and later `entries()` calls get the view.
- **c3z (20:29-20:43, trio F3+T, first version of the path recipe; log `WC\logs\C2-c3z-trio.log`):** the error changed from `/ (Is a directory)` to B3's own `java.io.IOException: zip view: archive path unknown` (lines 185-234), and no `[C3-zip]` line appeared: the hook on the JS-function dispatch did not run, so the engine resolves `getOrCreateZipFile()` through the class-resolved invoker. Version 2 hooks both dispatch paths: `c3-zip-engine-path` on `{let e=an(l,a.nArgs,a.d);` (invoker called as `(runtime, receiver)`) and `c3-zip-engine-path-js` on the JS-function path; each anchor is found once in v30's translator.
- **c3z2 (20:47-20:54, trio F3+T with version 2; build `OUT\C2-c3z2.html`; reload path F3+T; log `WC\logs\C2-c3z2-trio.log`): clean.** Start-up reload `Resource reload finished after 2417 ms` (line 152); F3+T (line 185) gives `Resource reload finished after 978 ms` (line 186); no `/ (Is a directory)`, no `archive path unknown`, no `Reload listener ... failed`, with Polydium's MixinZipPackIndex active. GUI 0.86 (`OUT\C2-c3z2-trio-errors.png`).
- Still to run: a 140-jar run for the engine-ZipFile callers (ModernFix, quick-pack's Apply Packs), B4's vanilla-caller case (section 5 command).

### Reading of the 6 (b3) and the planned port

- `opengl/MixinGlBufferNoUnmapFlush` (`DirectStateAccess$Core` and `$Emulated`): `@Inject(method="flushMappedBufferRange", at=HEAD, cancellable=true)` that always cancels. On a desktop driver that is safe only because `opengl/MixinGlBufferMapFlags` clears `GL_MAP_FLUSH_EXPLICIT_BIT` (16) on write maps and `MixinGlBufferStorageCoherent` adds `GL_MAP_COHERENT_BIT` (128) to persistent storage, so the driver sees the writes without a flush.
- In Webcraft both 26.3 DSA classes forward the flush to Webcraft's own `com.mojang.renderpearl.backend.opengl.GlApi` (`glFlushMappedNamedBufferRange` / `GlStateManager` path; javap of `WC\engine-classes\port\...\DirectStateAccess$Core.class` and `$Emulated.class`). The engine table shows GlApi keeps a CPU shadow per mapping (`shadowFor(III)Ljava/nio/ByteBuffer;`, `rangeFor(I)...GlApi$MappedRange`), i.e. the browser has no coherent mapping and the flush is where written bytes reach the GPU buffer. That is consistent with every mapped-buffer upload of the lobby's draws being dropped (black frame). Not confirmed by a trace; b4 tests the single class.
- b4 shows the single class is not enough (see table). Second reading: `vulkan/MixinDynamicGpuDataPersistentWrite` writes uniforms straight into a persistent view of `MappableRingBuffer` (`MixinMappableRingBufferPersistentMap`, mapped once with `buffer.map(false, true)` and never unmapped) when `MixinGlBufferMapFlags` is active; with Webcraft's shadow mappings those writes would never be flushed either. That pair is now the strongest suspect; not tested.
- Open question for the port (to the conductor): on Webcraft's GL the flush/unmap is the upload itself, so a port that keeps Polydium's skip "only where mapped memory is coherent" never skips there. Whether such a row counts as a real port or goes on the C2 opengl/* list ("job not carried over; Webcraft's GlApi does the upload") needs a ruling.
- Earlier plan, kept for reference (not written yet): keep Polydium's skip where its premise holds, i.e. only when the mapping is coherent on the GL that serves it; on Webcraft's GlApi (shadow mappings, no `GL_ARB_buffer_storage` coherent memory) the flush stays, because there it is the upload itself. The other five b3 mixins stay as shipped unless b4 shows the single class is not enough.

## 3. In-world blank frame

Not started (time). C2's r2w3 evidence stands: the last mod error was `ClassCastException: web/engine/Other$574 cannot be cast to net/minecraft/network/protocol/Packet (at net.fabricmc.fabric.impl.networking.splitter.FabricPacketSplitter.encode)` during `handleConfigurationFinished`. With the b3 finding, the missing HUD in that run may also be the dropped mapped-buffer uploads; to check after the port.

## 4. F3+T with A2's reload fix

`reload-ready.txt` landed 19:46. Its paths are wired into my builds (`WC\tools\lobby-diag.py`: `A_PORTS_DIR = webcraft-A2\ports` in place of A's 25, `STANDINS_JAR = webcraft-A\standins\webcraft-awt-standins.jar`, recipe `webcraft-A2\recipes\080-A2-collections-sequenced.json`). Trio F3+T on that build: clean (c3z2, section 2). Full 140-jar F3+T: not run yet (time).

## 5. Final run

Not run yet. Build recipe for the integrator, as used in c3z2 and the bisect base c3a:
- recipes (reapply.py format): `C2-polydium-rest\recipes\040-ctor-wrapop.json`, `041-gameconfig-gamedata.json`, `042-gameconfig-game-field.json`; B3's `b3-zip-*` (read-only copy `WC\recipes-extra\b3-zip-only.json`); **this task's `047-c3-zip-engine.json` (copy in `C3-polydium-leftovers\recipes\`) in place of B4's 047**; A2's `080-A2-collections-sequenced.json`.
- entries: `C2-polydium-rest\ports\C2-entries.json` (37), B5's `b5-entries.json`, A2's `webcraft-A2\ports\*.json`, then D's v29 ports; GPU relocations `WC\gpu-relocations-C.json` (C2_GPU=1).
- Command: `set C2_GPU=1` (and the A2/B5 env of `lobby-diag.py`), then `python WC\tools\locked.py python WC\tools\c-cycle.py c3f --all wait:WebModErrorsScreen:600 sleep:15 records shot:{set}-errors clickif:WebModErrorsScreen:858,641 sleep:30 chord:F3,T sleep:90 shot:{set}-after-f3t click:397,430 sleep:8 click:342,345 sleep:10 shot:{set}-packs click:654,647 sleep:60 shot:{set}-applied records`.
