# Plan review, round 1 (Webcraft mod pack)

Reviewer: kirocrew-worker, item it_9f0ba123, 2026-12-24. Read-only review: no builds, no browser tests.
Paths below shorten `C:\Users\JJ\Documents\Codex\2026-12-08\con\work` to `WORK`.

## Wrong or shaky premises

1. **"PolyPlus and OneConfig stayed inactive in the AWT probe, so the menu was never reached" misreads the log.**
   - Evidence: `WORK\webcraft-upstream\kiro-awt-probe.log` and `kiro-awt-base.log` (MOD RECORDS line): fabric-api is also `"status": "inactive"` in both runs, with and without the shim, and has no errors. So "inactive" is not a failure signal for that test.
   - The probe subset `WORK\webcraft-upstream\kiro-pp.json` includes `sodium-shadowy-path-blocks-fabric-7.0.0.jar`, which KIRO-NOTES.md (v27-v28 section) adds on purpose to force WebModErrorsScreen. Both logs end at `screen=WebModErrorsScreen` (frame 15). The PolyPlus lobby cannot appear while that screen is on top, with or without AWT.
   - Change: A's lobby tests must leave sspb out (or dismiss the errors screen), and must read PolyCompose's own log line ("AWT is missing from this Java runtime" / "the UI has been disabled", from `ComposeSupport.probe()`) to judge the shim, not the mod record status.

2. **The real first blocker for A is probably the GPU backend accessor, not only AWT.**
   - Evidence: the same probe log records `blaze3d.GpuDeviceAccessor ... left out: No candidates were found matching backend:Lcom/mojang/blaze3d/systems/GpuDeviceBackend; in com/mojang/renderpearl/api/device/GpuDevice`, and `GlDeviceAccessor` left out (target `com.mojang.blaze3d.opengl.GlDevice` not found).
   - `decompiled_src\polycompose-26.2-fabric-3.0.10\src\org\polyfrost\compose\minecraft\render\GpuBackend.java`: `detect()` returns `Kind.OPENGL` when `backendObject()` is null, and `isVulkan()` returns false. That is exactly what happens when the accessor is left out. `render\OffscreenTarget.java:91` then takes the GL FBO-id path (`RenderTargetFbo.getFboId`), and `warmup\GpuWarmup.java:146` calls `GL11.glGetInteger`; `profile\GlGpuTimer.java` uses GL15/GL33 queries.
   - The renderer itself is fine: `render\blaze\*` has 0 references to `org.lwjgl.opengl`, against 42 in `render\gl\*`, and the screen code imports `render.blaze.Recording`/`UiBlur`.
   - Change: add to A's scope a port that makes `GpuBackend` report a non-GL backend (for example `structural=true`, kind OTHER) and skips GpuWarmup/GlGpuTimer. Also check that Webcraft provides `org.lwjgl.stb.STBTruetype` (used by `font\StbFonts.java:28-34`).

3. **About 107 stand-in classes is likely far more than needed. A cheaper route exists.**
   - Webcraft's JVM does not fail on a missing class when the class is only referenced. `WORK\webcraft-b69\jvm-original\js_translator.js`: `loadClass` falls through to `_getOrCreateStub(t)` (`isStub:!0`), and `NoClassDefFoundError` is thrown only when a stub is actually used (`if(a.isStub&&ja(e,a))throw ...NoClassDefFoundError`). Only classes that are really constructed or called at runtime need stand-ins.
   - PolyCompose turns its UI off from one gate: `screen\ComposeSupport.java` `probe()` checks `Class.forName("java.awt.Toolkit")`, then `awtInitFailure()` initializes `java.awt.event.KeyEvent` and `androidx.compose.ui.input.pointer.PointerIcon`. `recordSceneFailure()` turns it off for good on any AWT LinkageError.
   - Change: make A's first step (a) a source port of `ComposeSupport.probe()`/`awtInitFailure()` to return null, plus (b) stand-ins for only the classes that are used at runtime: `java.awt.event.KeyEvent` (constructed at `screen\ComposeScreen.java:2244`), `java.awt.Component` (`screen\DummyComponent.java`), `java.awt.Cursor` (`ComposeSceneContextImplKt.java`), and `datatransfer`/`GraphicsEnvironment` for the clipboard. Grow the list from NoClassDefFoundError logs, not from a static reference count.
   - Compose's native Skia is not needed: `polycompose-core-3.0.10.jar` ships its own `org/polyfrost/compose/skiko/*` (PolyGraphicsLayer, SkiaGraphicsContext), and no skiko native jar is bundled (nested jar list of `input_mods\polycompose-26.2-fabric-3.0.10.jar`).

4. **java.* classes from a mod jar are visible, but they cannot replace Webcraft's own java.awt classes.**
   - `_classExists` checks `ye(a)` (native) and then `this._engine.hasFile(a)` (jar files). `loadClass` order is `ye(t)` -> `Ie(t)` -> `_engine.generated(t)` -> stub. No `java/` prefix ban was found ("Prohibited" occurs 0 times). The probe shim jar loaded as `webcraft_awt_shim` "active".
   - So a stand-in jar works for classes Webcraft lacks. For the roughly 49 java.awt classes Webcraft already provides (list in that file: Color, Font, Graphics2D, image.*, geom.*, ...), Webcraft's own versions always win. A stand-in cannot add missing methods to those classes. That needs a hook edit in Webcraft's JS, which is beta-specific (see point 6).
   - Change: A's hand-over must list which needed AWT classes are native (and whether they lack methods) and which are new.

5. **"Bundled into the HTML so JJ installs nothing extra" has no known mechanism yet.**
   - Mods live in IndexedDB `minecraft_web263` under `/config/mods/` (`WORK\webcraft-upstream\kiro-stale-repro.py`, seed step). Only source ports (class byte pairs) are built into the translator today. The translator cannot ship a new class with that mechanism.
   - Change: name one owner and one way. Either D adds a built-in "extra classes" table to the translator that `_engine.generated`/`hasFile` can serve (one hook edit, ported per beta), or the HTML writes the shim jar into `/config/mods/` on first boot. A should deliver the classes plus a jar. D (round 2) should own how they get into the HTML.

6. **D: "move all v29 fixes" covers more than p-jvm, and there is no assets_index fix to keep.**
   - The beta.54 edits are not all in the translator. `WORK\webcraft-upstream\patched-js` differs from `original-js` in `js_boot_main.js` (66077 -> 68612 bytes), `runtime.js` (13141 -> 15162) and `js_modrinth.js` (153276 -> 153186), as well as `js_translator.js`. `kiro-port-diff.py` was only run on the translator member.
   - The port numbers agree: `jvm-patched\js_translator.js.failed.json` has 37 failed hunks (so 6 of 43 applied). One of the 37 is the 4,934,973-character insert of `webcraftGpuRelocations` plus the `webcraftSourcePorts` table. That block is self-contained and should carry over as-is. Only its few anchor points (`return webcraftSourcePort(e);`, `var ported=webcraftSourcePort(t)...`, the GuiGraphics rename guard, cache keys `v63/v64-beta54-nec-async`) need re-finding by hand.
   - `repack.py` only knows the beta.54 layout (`p-ppmd`/`js_all`, `source=root/'webcraft-26.3.3-beta.54.html'`), and `WORK\webcraft-b69\repack.py` differs from it by only 2 lines. D needs a new packer for the beta.69+ `p-jvm` chunk. The beta.70 `p-jvm` (`jvm-b70.bin`, 6,827,761 bytes) is decoded but not yet unpacked into `js_bridge.js`/`js_translator.js`.
   - assets_index: `fix-webcraft-cache.html` clears `minecraft-offline-cache`, `minecraft-web` and `webcraft.ota.pendingBoot`, and JJ says it did not help. The string `assets_index` does not occur in either translator. So no fix exists yet to "keep".
   - Change: split D's assets_index part into "reproduce and fix". Ask JJ for the DevTools console text, and test with a persistent profile that first opened v29 and then stock beta.69 from the same `file://` origin (`kiro-stale-repro.py` exists for this). Until then, D's Done-when must not claim the issue is fixed.

7. **D's beta.70 move is a precondition for every round-2 port. Round 1 as written puts it in parallel with work that depends on it.**
   - A/B/C build on v29/beta.54. Source ports are keyed by the mod's original class bytes (`PortFabricPackMixin`, "original hash d8aee731b3", KIRO-NOTES.md v25), so most of them should carry to beta.70. But "left out" reasons depend on the beta's 26.3 class shapes: renderpearl references go from 19 (beta.54 translator) to 20 (beta.69). Any A/B/C fix done as a hook edit must be redone per beta, as point 6 shows.
   - Change: keep A/B/C on v29 in round 1, but (a) allow source ports only, with no new hook edits (or each hook edit recorded as an anchor plus replacement in D's re-apply script format), and (b) in round 2, re-run each hand-over's own test subset on v30 before the full-pack test, so a beta difference shows up per task rather than as one full-pack failure.

## Collisions and shared files

8. **All four tasks edit one 8.5 MB minified file, and the scripts write to shared folders.**
   - Every port goes into `webcraftSourcePorts` in `patched-js\js_translator.js` (8,565,008 bytes) and bumps the shared `vNN-beta54-...` cache keys (KIRO-NOTES.md pipeline). Merging four edited copies of that file in round 2 is error-prone.
   - `test-subset.py:5` and `kiro-gui-test.py:6` read builds from `root.parent.parent/'outputs'`, and `repack.py:4` needs `root.parent/'webcraft-cap'`. Work-folder copies only work as siblings under `WORK`, and then all four share `con\outputs`. `kiro-pd-ddmin.py` writes and deletes `webcraft-pd-dN.html` there, and the tests write `webcraft-beta54-ports-vNN-*.png` named by version, so two tasks building "v30" overwrite each other.
   - Change: each hand-over delivers its ports as files (`PortX.java`, original and ported `.class`, plus a small JSON entry), not as an edited translator. Each task uses a task prefix in its build names (`A-v29a.html`, ...). D's re-apply script inserts all port entries and sets one cache key.

9. **A, B and C overlap on the same mods.**
   - PolyCompose is itself a "partial" mod (GpuDeviceAccessor and GlDeviceAccessor left out, point 2), so it falls in B's set of 34 as well as A's scope. PolyPlus and OneConfig may be in B's 34 too.
   - The GUI-hiding interaction C is shrinking is OptiGUI + PolyCompose + Polydium (KIRO-NOTES.md v27-v28; `kiro-gui-trio.json`). Once A turns PolyCompose's UI back on, the GUI path changes, so C's minimal set may no longer hold.
   - Change: give PolyCompose, PolyPlus and OneConfig to A only and exclude them from B. A keeps all Polydium perf mixins off, as in v29. In round 2, re-run C's result with A's ports in place.

## Memory and time

10. **Four parallel browser-testing tasks will not fit in about 4 GB of free RAM.**
    - The plan locks only full-pack tests. A subset that contains PolyPlus (75 MB jar), OneConfig (13.7 MB) and PolyCompose (15.8 MB) still means a headless Chrome with a large heap, plus Python and the agent itself. C's loop also repacks a roughly 120 MB HTML on every test (`kiro-pd-ddmin.py` -> `kiro-pd-variant.py`).
    - Change: put one global lock on every browser test (or a semaphore of 2 for subsets), with the full pack exclusive. Have each task check `resource_status` before a test.

11. **C has no time cap and may take hours.**
    - `WORK\webcraft-upstream\kiro-pd-dd.json`: 104 mixins still off, chunk 26, pos 26, and only 6 tests logged (n 100 -> 106). Every test is a full repack plus a trio run. Halving to chunk size 1 over 104 items can take dozens of runs, and fewer while the GUI-hiding interaction stays multi-mixin.
    - Change: give C a budget (for example 2 h or N tests). "Re-enable the 267 mixins outside the 104, with GUI and full pack checked" counts as an acceptable partial result.

## Acceptance bars and Done-when

12. **"File exists, minimum size, newer than dispatch" does not check any of the goals.** Suggested content bars:
    - A: a screenshot plus a logged screen class showing PolyPlus's lobby screen (not TitleScreen or WebModErrorsScreen), from a subset without sspb, after a page reload. The log must not contain "the UI has been disabled". JJ's goal says "after a reload".
    - B: a table of every one of the 34 mods, each row either "ported" (with the log showing no "left out" for that mixin) or "cannot run in a browser" (with the reason). The table must have 34 rows.
    - C: the list of mixins kept off, plus a `kiro-gui-check.py` pass on the trio and on the full pack with the rest switched on.
    - D: the `webcraft-version` meta reads beta.70 or newer. The updater is shown disabled (the edit is named, and an offline reload keeps the patched translator). The full pack reaches the mod-errors screen with buttons drawn and has at least the v29 counts (92 active / 45 partial / 4 error from v23, updated to v29's). The re-apply script runs cleanly on both beta.69 and beta.70.

13. **Missing from Done-when.**
    - The full pack loads into a world (only the mod-errors screen and menus have been checked so far).
    - The PolyPlus menu appears after a reload with the full pack, not only in a subset.
    - JJ's own Chrome assets_index error (point 6).
    - What happens to JJ's existing IndexedDB (mods and worlds in `minecraft_web263`) when he moves from v29 to v30. Both pages share the `file://` origin.
    - A copy to `C:\Users\JJ\Desktop\Webcraft\` with a clear name. The older builds (v23-old, v26-no-buttons, v28) are already there.

14. **Small items.**
    - `repack.py` runs `node`, which is not on JJ's PATH. Tasks need the `ELECTRON_RUN_AS_NODE=1` KiroCrew.exe route or whatever Codex used; check before dispatch.
    - Every copy of the 1.6 GB work folder is fine for disk space (1 TB free) but takes time to make. Copy without `outputs`-style artifacts and old `*.html` builds where the task does not need them.

Not checked: the 34 partial-mod list itself, beta.70's p-jvm contents (not unpacked), whether Webcraft provides STBTruetype, and anything that needs a browser run.
