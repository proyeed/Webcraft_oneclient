# A11: what happens after OneClient's loading bar reaches 100% in preview b88-2 (item it_788a8821)

**Current result (2026-12-26 17:25 PST): cause A fixed in source (beta.88 patch 190, static checks only); cause B is waiting for JJ's message, and the steps to find and restore the mod are in section 7.** Earlier (16:40): two causes found in code. Both match JJ's reports ("after the OneClient screen gets to max it puts the normal screen back"; "it said something failed and it resets and it then works after"; a fully black page at 16:06). Neither can be told apart from the other, or fixed for real, without JJ's exact message or a log of his start (no browser tests here). The A11 brief named a third reading, the vanilla title screen replacing the OneClient lobby; section 4 rules it out from the build. Static only, no browser test.

Preview: `C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b88-2.html`, built by `handover\B88-beta88\p3\build.py` (`p3\NOTES.txt`, `p3\build.log`). Its scripts are unpacked in `p3\x-out\` (translator, bridge, boot scripts). WC88 = `C:\Users\JJ\.kiro\crew\workspace\webcraft-b88-src` (13d9d33).

## 1. Cause A: the vanilla Mojang loading screen over OneClient's first-start card (certain from code; happens on every first start)
1. **First start, first load:** `Minecraft.<init>` makes `LoadingOverlay(..., fadeIn=false)`. PolyPlus `MixinLoadingOverlay.polyplus$claimInitialLoad` calls `StartupOverlay.begin(fadeIn=false, gameLoadFinished=false)`, which brands it. **This is OneClient's loading bar, which runs to 100%.**
2. **Webcraft's own second reload:** while that first load runs, Webcraft extracts the mods' asset packs. WebMods `syncExtractedResourcePacksInRepo` (`WC88 target_teavm_263/src/main/java/net/minecraft/client/web/mods/WebMods.java` ~7126) selects them, sees an overlay is still up, and schedules one coalesced reload "once boot completes" (`scheduleCoalescedDynamicModelReload`). S5 found this reload on every first start; recipe 160 removes it on later starts, because `options.txt` is now saved.
3. **That reload** is `Minecraft.reloadResourcePacks()` -> `reloadResourcePacks(false, ...)` -> `new LoadingOverlay(..., fadeIn=true)` (Webcraft's port `Minecraft`, javap of `WORK\x\eng70port\port\net\minecraft\client\Minecraft.class` offsets 195-229).
4. **PolyPlus covers a later reload only on its own shell screens.**
   - `begin(true, ..)` is false, so the overlay is not branded.
   - `StartupOverlay.ownsReload(true)` (javap of the jar class) returns true only if `ScreenRouter.originOf(currentScreen) != null`, the screen is not a connection screen, and the player is not on a remote server.
   - `originOf` is a typeSwitch over `PolyPlusLobbyScreen`, `PolyPlusMainMenuScreen`, `OneClientPauseScreen` and `ShellScreen` (BootstrapMethods #1 of `ScreenRouter`).
5. **On a first start the current screen at that moment is `PolyPlusOnboardingScreen`**, the "Agree / Skip setup" card. It extends `OneConfigComposeScreen` and is none of those four, so `originOf` = null and PolyPlus leaves the reload to **Minecraft's own Mojang loading screen**. When that reload ends, the onboarding card is back.
6. **On desktop this never happens:** there is no second reload during a first start. Later reloads, such as changing packs from the lobby, happen on shell screens, so PolyPlus draws them. So this is a Webcraft-only gap. It is **what JJ sees as "puts the normal screen back"**. It also explains the red/black full-screen Mojang overlay.

## 2. Cause B: "<mod> failed to load - restarting without it..." (Webcraft's own recovery; matches "something failed, resets, then works")
Webcraft has three recovery paths in `p3\x-out\js_all\js_boot_main.js` (beta.88 boot script):
- offset ~56568, "Preparing mods": `engineBegin` throws, then `engineRecoverFromFailure(e, "Preparing mods")`, then `bootRecovery("mods", "<culprit> failed to load - restarting without it...")`, then **`location.reload()`** after 450 ms.
- offsets ~62499 and ~69473, "Starting game with mods": `main()` or a later step throws. The console says `[26.3-offline] modded game failed; recovering so game still loads`, the screen shows `"<culprit> failed to load - restarting without it..."` (or `"A mod failed to load - restarting without broken mods..."`), then **`location.reload()`** after 500 ms.
- `engineRecoverFromFailure` (translator ~15896622) records the culprit in the session's `failedMods` and **sets that mod's entry to `false` in the persisted mod set**. It does this up to 2 times (`recoverTries`).
- So the page reloads (a **fully black page** while the 134 MB HTML reloads and the engine wasm compiles), and the next boot **runs without that mod**: "it then works after". This persists, so **JJ may now be running without one mod** and not know it.
- Which mod, and why, is in JJ's own browser only (the message on screen; the console line; Webcraft's Mods screen, which lists a failed/disabled mod; localStorage `minecraft.webmods.session.fb`). None of my runs shows this on beta.70 with the A-series set at 140 jars (a6j2, a7s2: no `modded game failed`). So it would be specific to beta.88 / b88-2, and I have no beta.88 140-jar boot log (search of all logs from the last 30 h: none reaches the resource reload).

## 3. The vanilla "Resource reload failed, restoring" chain (checked; fixed in b88-2 as far as code shows)
- On beta.70, every 140-jar boot without S4 recipe 140 had it: `The engine has no java.util.zip.ZipFile.getInputStream(ZipEntry) for mods (asked by IoSupplier.lambda$create$1)`, then `Reload listener net.minecraft.client.renderer.ShaderManager failed: NullPointerException`, then `Resource reload failed, restoring [...]` and a third reload. Seen in WORK `a6j2.log` 6841, `a7s1.log` 6847, `a7s2.log` 6830 and S1 `t4c2-*`/`t4c5-*`; gone in `t4c6-*` and s4a (with 140).
- b88-2 carries 140 (`37__140-S4-engine-zipfile-entry-stream.json`, all three parts `exact x1` in `p3\build.log`). The applied code is in `p3\x-out\jvm\js_translator.js` (`[S4-140]` at 12010229), and its helpers exist in beta.88: `_inflateGzip:Me` in the runtime object; `__wcZipBytes` / `__wcZipIdx` in the same zip view.
- If this chain still happened, JJ's message would be Minecraft's toast "Resource reload failed", then a second Mojang loading screen. That is the same "normal screen", but without a page reload.

## 4. Reading (b), the vanilla title screen instead of the lobby: ruled out from the build
- b88-2 carries A4 093 (`20__093-A4-early-class-mixin-field-inits.json`, the lithium VicinityCache fix that stopped the 140-jar lobby fallback), A3 092, A6 094 and A8 170.
- Recipe 170 only makes `Minecraft.allowsRealms()` false. Its applied text in `p3\x-out\jvm\js_translator.js` (bound to `E._engine`) changes no screen choice.
- Webcraft's port `TitleScreen` has no Realms button. PolyPlus picks the lobby through `MainMenuReplacement`, which does not read allowsRealms.
- Better Screens (betterscreens-4.0.4) has no title-screen replacement in its mixin list relevant here (not re-checked in depth).
- "Whole desktop-code file": the E-series kept-mesh recipes (E9 095/096) and the PolyCompose accessor ports are left out of b88-2 on purpose (`p3\NOTES.txt`: "card blanks"). They decide how the lobby card draws, not whether the lobby or the title screen is shown.

## 5. The black page at 16:06
- Webcraft's loader page shows its own boot stages. Minecraft's first frames show Mojang's or OneClient's overlay. So a fully black page with nothing drawn is **not normal** at the point JJ was at.
- It fits cause B: `location.reload()` reloads the whole page, and the screen stays black until the loader paints again.
- It also fits a long main-thread stall during the second reload of cause A, when the canvas presents nothing for a while. S4 measured about 190 s of texture re-reading in that reload at 4x throttle.

## 6. Cause A fix: fold the extracted mod packs into the first load (conductor ruling 16:50: mine; the start-up speed task keeps out of this path)
**Patch:** `190-A11-fold-mod-packs-into-first-load.beta88.patch` (this folder; generator `C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-A2\tools\make_a11_fold.py`). Two files:
- `WebMain.boot`, right after the first-run `options.txt` seed and before `new Minecraft(...)`, calls the new `WebMods.foldExtractedPacksIntoFirstLoad(optionsFile)`.
- **`WebMods.foldExtractedPacksIntoFirstLoad`** follows the same rules `activateEnabledMods` uses right after the constructor:
  - It covers enabled data/asset mods, and translated mods whose packs are neither deferred (`shouldDeferExtractedPacks`) nor loaded by the engine (`engineLoadsPacksOf`).
  - For each one that needs it (`needsResourcePackRefresh` / `needsDataPackRefresh`), it runs the same `extractModPacksInternal(mod, bytes, false)`, writing the same `__mcweb_mod_*_assets.zip`.
  - It then adds `file/<pack>` to `resourcePacks` in `options.txt` (Gson, keeping what is there; a new line if none) through `OptionsStorage`, the store Minecraft reads.
  - Log: `[webmods] A11: N extracted resource pack(s) in the first resource load (M added to options.txt)`. Any error is caught and logged; then `install()` works as before.
- **Effect:**
  - Minecraft's first `Reloading ResourceManager` already lists the mod packs.
  - `install()` then finds the zips present and selected, so `syncExtractedResourcePacksInRepo` sees `changed = false` and schedules no reload. A first start loads once, under OneClient's bar.
  - Nothing is hidden or skipped: the same packs, built by the same code, load in the first load instead of a second one.
  - No mod code is changed. The `pendingReload` / coalesced-reload paths stay for real later changes (adding a mod, the dynamic-registry reload).
- **Not covered:** a second reload that `drainClientDynamicRegistryAndRefreshAttrPacks` schedules when JVM mods register new blocks or items (`WebMods.java` ~6860). That one is driven by the mods' registrations, not by packs. In the beta.70 logs the second reload follows the pack extraction (`a7s2.log` 2074-2077, then 6782), and no item-growth reload shows separately. If one does show in a beta.88 log, it is the next item.
- **beta.70:** no recipe. `WebMods`/`WebMain` are Java compiled into the engine wasm, so a beta.70 or stock-HTML recipe cannot carry this. It needs the beta.88 **source build** (B88 `b88-source` + Gradle). The recipe-built preview path (p3) cannot include it.
- **Checks (static):**
  - `git apply --check --cached` is clean on **13d9d33** (WC88, index = 13d9d33) and on B88's integration branch **`b88-source` d4195d9** (same patch).
  - `javac -proc:none` on the patched `WebMods.java` / `WebMain.java` without a classpath: inside the new method, every error is a missing external symbol (Gson, `ModJarInspector`, `WebSaves`, `OptionsStorage`). There is no syntax error and no unresolved reference to `WebMods`' own members (`scanStorage`, `mods`, `InstalledMod`, `extractModPacksInternal`, `needs*Refresh`, `shouldDeferExtractedPacks`, `engineLoadsPacksOf`, `topoSortInstalledMods`, `readBootedProfile`).
  - Not run: no Gradle build and no browser.
- **shortcut:** the fold scans the mod folder once more before `install()` does (one `ModJarInspector.inspect` per stored jar). The jar bytes are read only for mods that need extraction and dropped right away. If this shows in start-up time, hand the scan to `install()`.
- **Time it should save (for the start-up speed task):**
  - The whole second resource reload on a first start. S5 put that at about 240 s between menu and usable at 4x throttle on c6 (S5 HANDOVER section 1). S4 measured the texture re-read in it at about 190 s at 4x (`S4 HANDOVER` line 91).
  - On beta.70 runs without recipe 140, also the third "restoring" reload (S4: about 355 s, 637 s to 992 s at 4x).
  - On warm starts, 160 already avoids the second reload, so the saving is first starts only (and any start whose `options.txt` lost the packs).

## 7. Cause B: where Webcraft keeps the mod it switched off, and how JJ sees and restores it
- **Store:**
  - `engineRecoverFromFailure` (beta.88 translator, `p3\x-out\jvm\js_translator.js` ~15896622) writes the boot session with `Ps(window, {set, failedMods, recoverTries, ...})`.
  - The key is **`minecraft.webmods.session`** in **sessionStorage**. The fallback **`minecraft.webmods.session.fb`** in localStorage is used only when sessionStorage fails.
  - `set[<jar file>] = false` turns the mod off. `failedMods[<jar file>] = {id, mod, version, stage, detail}` says why.
  - The try counter is `recoverTries` (at most 2 automatic restarts); `minecraft.webmods.engineTries` and `minecraft.webmods.engineLast` are in localStorage.
  - Because the main copy is sessionStorage, the switch-off lasts **for that browser tab**. A new tab starts from the full mod list again, unless the fallback was used.
- **Steps for JJ** (no tools needed):
  1. **See it:** in the game, open Webcraft's **Mods** screen (title or pause menu, "Mods"). The mod that failed is marked failed or off, with the error.
     Or press F12, Application, Session storage, `file://`, key `minecraft.webmods.session`, and look under `failedMods` for the jar name and `detail`. Please send that `detail` text.
  2. **Switch it back on:** turn the mod on again in the Mods screen. Or close the tab and open the preview in a new tab: sessionStorage is per tab.
     If it is still off, F12, Application, Local storage, delete `minecraft.webmods.session.fb`, then reload.
     The same failure will switch it off again until its cause is fixed, so the `detail` text is what I need.
- **Mods most likely to throw in "Preparing mods" / "Starting game with mods" on beta.88 at 140 jars** (code review, not observed):
  1. **The rebound recipes.** b88-2 carries 22 U1-only recipes whose minified names `tools\rebind.py` re-bound (`T`->`E`), and M1 120 with a fuzzy rename (`f`->`g`, `Jc`->`ih`, `g`->`m`). A wrongly bound name throws a TypeError ("x is not a function") inside the translator during mod preparation. Webcraft then blames the mod being prepared at that moment, which is not necessarily the guilty one. Mods touched by those recipes: Cubes Without Borders (U1 046/048), Async Logger (045), the X2/X3 member ports (051/061), text-to-speech (071), W3 java.lang.foreign (090).
  2. **Upstream #148 (beta.88, compiled IC changes) together with our interpreter/IC recipes** S1 020/021 and S3 100 (compiled calls by receiver): the combination is untested (B88 HANDOVER section 2). A failure would hit whichever big mod first takes a changed call path: PolyPlus, PolyCompose, OneConfig, Polydium, c2me.
  3. **Upstream #139's native scan with our recipe 161:** that only refuses mods and gives a "Not supported" badge. It is not this restart.
  4. **Our live ports that bind 26.3 members by name** and are new since the last 140-jar run (a7s2): A7's 54 entries, A8's three, and A8 170. A NoSuchMethod/AbstractMethod error in a class loaded at start names its mod directly (as PolyBlur BlurPrewarm did in a7s1).

## 8. The blank page after F5 (JJ 16:17: "it's been 4 minutes since i reloaded, it's blank")
**What the page should show, in order, on a b88-2 reload with 140 jars:**
1. **Webcraft's loader** (the shell page): its boot-stage text and bar. It reads the 134 MB HTML, unpacks the engine (`assets`, `engine` marks), compiles the wasm, and prepares the mods ("Preparing mods").
2. **Minecraft's first frames:** the first `LoadingOverlay`, drawn by PolyPlus as **OneClient's bar** (`StartupOverlay.begin`).
3. **The OneClient card or lobby.** On a first start, before fix 190: then Mojang's loading screen for the second reload (cause A), then the card again.

**Paths that leave the page fully blank, and the F12 Console lines that tell them apart:**
- **Cause B's restart loop:**
  - `[26.3-offline] mods failed to prepare; continuing without broken mods`, or `[26.3-offline] modded game failed; recovering so game still loads`, or `[26.3-offline] modded startup failed; recovering`.
  - Then the page reloads (the console clears unless "Preserve log" is on).
  - It stops after 2 tries (`recoverTries`).
  - The same red error just before it names the cause.
- **Construction failure (Java side):** `[26.3-web] construction failed: <class> msg=...`, then `[26.3-web] cause0 ...` frames. Then `WebMods.engineHoldAndReload` reloads without mods.
- **Stalled before the first frame:**
  - No `[26.3-web] Minecraft constructed in Nms; starting frame loop` line, or no `[26.3-web] frame 0 screen=...` line after it.
  - Or `frame attempt N failed (... presented frames stuck at M)`: that is the in-world kind of stall from A6.
  - Red errors right before it say where.
- **A long reload with nothing presented (cause A):** a second `[INFO] minecraft - Reloading ResourceManager: ...` line, and `[26.3-web] frame N screen=... overlay=LoadingOverlay` lines that stop advancing for minutes.
- **The loader never paints:** none of the above. At most `[26.3-offline] warm-boot mod engine hit from IndexedDB cache`, or nothing at all, with a red error from the shell such as `[26.3-offline] startup failed`.

**Ask JJ for:** every red line, plus the last 10 lines before the page went blank. "Preserve log" (Console settings) keeps them across Webcraft's own restart.

## What JJ should see in the next preview
Once the next preview is a source build with patch 190, a first start shows Webcraft's loader, then OneClient's loading bar once, then the OneClient card. No Mojang loading screen and no reset come after it. Cause B's reset stays until we know which mod Webcraft switched off.