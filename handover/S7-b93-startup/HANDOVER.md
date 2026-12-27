# S7: where b93-2's start-up time goes, why the bar went back to 0, and the b93-4 speed recipes (item it_bfa341ba)

Written 2026-12-27 about 11:05 AM PST. `S7` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\S7-b93-startup`.
**Static checks only. No browser run on JJ's PC** (JJ is online and testing himself).
Output name changed by the conductor at about 11:00: this task builds **b93-4** (on top of B93-3's inputs), not b93-3. b93-2 is untouched.
Build: done, section 6.

## 1. Short answer

- **"The bar was half way and reset to 0" is not a restart and not a second compile.** It is two things together:
  1. Webcraft's own loader bar (the "Compiling" screen) can never go backwards: `MinecraftWeb.bootStage` keeps `r = Math.max(r, t)` (boot slot 4). It only drops on a page reload (`bootRecovery` sets 5%, then `location.reload()`).
  2. After the loader, Minecraft's loading screen runs **two full resource loads on every modded start**, first start and F5 alike. The first bar ends at roughly half, because the main thread draws only about 15 frames during it and Minecraft's bar creeps toward the real value by 5% per drawn frame. Then Webcraft starts the second load and the bar starts again at 0.
- **The slow part is every start, not only the first.** In our 140-jar runs on this PC, from page open to the OneClient lobby: first start 297 s, F5 231 s (b90-4), and 305 s / 239 s (b90-5). The "Compiling" stage is 34 s cold and 24-26 s after F5. The two resource loads plus the menu build take the rest, about 260 s first start and 205 s after F5.
- **A reload during "Compiling" throws away that stage's work.** The Mixin weave runs as one synchronous job. Its result is written to IndexedDB right after the `[mods] client mixin timing` line. A reload after that line resumes warm, with 1049 of 1348 classes reused. A reload before it starts the weave again from 0. Saving parts mid-weave is not possible without splitting the weave into async steps (section 4).
- **Repeated reloads before the menu switch the mods off.** Every modded start adds 1 to the localStorage counter `minecraft.webmods.engineTries:<page path>`, and only reaching the menu resets it to 0. At 3, Webcraft starts **without mods**: "The mods did not start 3 times in a row, so the game started without them" (translator 16601579). Such a start looks fast only because the mods were skipped. This is in WHAT-TO-TEST.

## 2. Evidence: where the time goes (our 140-jar runs, full CPU speed, this PC)

Sources: `handover\CHK-b90-4\logs\chk1.console.log` (b90-4, clean storage, then F5) and `handover\CHK-b90-5\logs\chk5.console.log` (b90-5, same). These are the newest 140-jar runs with full Console logs. No b93 run exists, because JJ is testing.
Times are seconds after page open (the `navigated` line).

| step | first start | after F5 | Console line that marks it |
|---|---|---|---|
| Webcraft loader: unpack + engine | 0-7 | 0-1 (`warm-boot mod engine hit from IndexedDB cache`) | `[minecraft-web] boot: assets .. engine ..` |
| **"Compiling": Mixin setup + weave (client)** | 7-34 (setup 7.2 s, apply 19.4 s, reused 0/1348) | 1-26 (setup 8.3 s, apply 11.7 s, **reused 1049/1348**) | `[mods] client mixin timing: ...` |
| Minecraft constructor and bootstrap | 34-56 | 26-43 | `ModernFix reached bootstrap stage` |
| **Resource load pass 1** (Minecraft's loading screen) | 56-95 (38.8 s) | 43-80 (36.7 s) | `Reloading ResourceManager:` ... `Resource reload finished after 38819 ms` |
| Menu build behind the bar (PolyPlus lobby scene, Lithium block-state init, server worker Mixin) | 95-192 | 80-143 | `boot: ... title 191.8s` |
| **Resource load pass 2** (Webcraft's deferred reload; bar starts at 0) | 192-264 (71.2 s) | 143-209 (66.4 s) | second `Reloading ResourceManager:` ... `after 71197 ms` |
| lobby drawn (`frame 176 ... overlay=-`) | 297 | 231 | |

b90-5 (chk5) gives the same shape: compile 35 s / 24 s, pass 1 38 s / 35 s, pass 2 78 s / 74 s, lobby 305 s / 239 s. After F5 the first bar again gets only 15 frames (447.9-522.1 s).

**Why the first bar stops near half:** `[26.3-web] frame N` lines show frame 0 at 82.7 s and frame 15 at 193.5 s. That is 15 drawn frames in 111 s. Minecraft's `LoadingOverlay` moves its shown progress 5% of the way to the real value per drawn frame (vanilla code; not re-read in the 26.3 bytes). After 15 frames the bar shows at most 1 - 0.95^15 = 54%. Pass 2 draws 160 frames (frames 17-176) and reaches the end. This matches JJ's "half way, then 0".

**Why pass 2 happens on every start:** beta.93 source (ace3e3b), `WebMods.java`:
- `drainClientDynamicRegistryAndRefreshAttrPacks` (line 6873) takes the mods' pending block and item registrations from the JS bridge (`drainPendingRegistrationsJson`, `_pendingDynRegs`). If it finds more blocks or items than before, it calls `scheduleCoalescedDynamicModelReload` (6936).
- While the loading screen is up, that sets `deferredResourcePackReloadNeeded`. `onClientTick` (1194-1200) then calls `mc.reloadResourcePacks()` on the first tick after the overlay closes. That is the 194.3 s line `[EMF] Clearing data for reload`, 2.5 s after the title.
- On a first start, the mods' extracted resource packs (`[webmods] extracted resource pack ...`, 4 lines at 79.7 s) also lead there (`syncExtractedResourcePacksInRepo`, 7126). After F5 there are 0 such lines, yet pass 2 still runs. So after F5 the trigger is the block/item registrations alone.
- The drain that sees the new blocks and items runs while pass 1 is already loading (pass 1 starts at 56 s; the mods' batch report is at 79.7-81.5 s). Pass 2 exists so that the mods' block and item models get loaded. It is real work that pass 1 missed, so it cannot be dropped. The fix is to hand the registrations to the game **before** pass 1 starts, so pass 1 already contains them (section 5).

**Compile-stage caches (translator, beta.93 + our recipe 010):**
- Mixin cache DB `minecraft_web263_mxcache`. Keys are `<CACHE_TAG>-v15:<side>:..` (whole result) and `<CACHE_TAG>-v16:<side>:..` (per class). `CACHE_TAG` is the build's own hash, so **every new preview starts cold**, and that is correct: new ports mean new woven bytes.
- Boot slot 6 **deletes the whole Mixin cache DB whenever the page's build stamp differs from the last page opened** (`webcraft.offline.build.stamp`). So switching between `b93-2.html` and `b93-2-lithium.html` (different `minecraft-cache-key`) made **every switch a cold compile**. On top of that, the cache keeps at most 4 entries in total (`so()` prune), so even without the delete, a second build pushes the first one out.
- Save point: `Ie(!0)` right after the weave, which calls `a()` (incremental `byKey` up to 1500 classes). No save happens before the weave ends (section 4).

Earlier start-up work, checked on beta.93 (b93-2 build log): S1 010/020/021/022/024/030/031/040, S2 050/060/070/080/081, S3 100/130/131, S4 140/150(=181), S5 160, S6 180/181/182 and A13 192 all apply (`ok`). S1 023 and S3 110 are replaced by beta.93's own code (#160/#163; B8 hand-over rows 76-77). A11's fold (patch 190) is a beta.88 **source** patch and is not in any recipe build, so pass 2 remains on first starts. S6's open Lithium item (about 28,000 caught NPEs in `BlockInfoInitializer`, so `PathfindingContextMixin` not in effect) is still open. It sits in the "menu build" row and is JJ's Lithium copy's biggest every-start cost after pass 2.

## 3. Changes (separate recipe files in `S7\recipes`, applied after B93-3's set)

Generator: `S7\tools\mk_s7.py`. All entries are exact x1 on b93-2-lithium's patched scripts (`S7\dry-on-b93-2L.txt`). No mod, mixin or port is changed or skipped.

| recipe | what it does | expected saving / effect |
|---|---|---|
| `210-S7-honest-load-progress.json` (boot:4, 2 entries) | Loader: the "Compiling" text names its phase and the seconds since page open ("Compiling: preparing mods (Mixin setup) · 7 s", then "Compiling: 1348 game classes woven (1049 from cache), starting Minecraft · 26 s", or "mod engine from cache"). In game: a small note at the top names each resource-load pass, "Loading resources, pass 1", then "Loading resources again, pass 2: Webcraft reloads once more for the mods' blocks and items, so the loading bar starts over at 0. This is not a restart.", then "Resources pass 2 done in 71 s". It hides 6 s after the last pass and turns itself off after start-up (a later F3+T reload is not labelled). | No time saved. JJ can see which step runs, how long it has run, and that the drop to 0 is pass 2. The text repaints only when the page draws (same moments the game draws a frame). |
| `211-S7-keep-mixin-cache-across-preview-switch.json` (boot:6 + translator, 3 entries) | Keeps a list of the last 2 build stamps opened (`webcraft.offline.build.stamps.s7`). When a page's stamp is in that list, the Mixin cache DB is **not** deleted (the shader cache still is, as before). The cache's prune limit goes from 4 to 8 entries (2 builds x client/server x v15/v16). A third, new build still deletes it all, as before. | Switching between b93-4 and b93-4-lithium: after each has been opened once, a start after a switch is warm instead of cold. Our PC: compile 34 s -> 24-26 s, server weave 9 s -> 2.7 s, about 17 s per start. At Chromebook speed (S6 4x numbers) about 200 s. Disk: up to about 2x the Mixin cache size (about 2 builds). |
| `212-S7-log-mod-registration-drains.json` (js_bridge, 1 entry) | One Console line each time the mods' pending registrations are handed to the game: `[S7-212] mod registrations handed to the game: N {"block":..,"item":..} at T s after page open`. | No time saved. It gives the exact times needed for the pass-2 fix (section 5) from JJ's own run. |

Checks:
- Dry run on b93-2-lithium's inputs plus the 3 files: 154 recipes, all 6 S7 entries `exact`, syntax check `ok 10 scripts` (`S7\dry-on-b93-2L.txt`).
- `S7\tools\t210.js` replays the real Console logs through 210's functions, cut from the built slot 4, with a fake page. Output: `S7\t210-chk1.txt` and `S7\t210-chk5.txt`. Both show the phases and both passes on the first start and after F5, at the right times.
- `S7\tools\t211.js` runs 211's stamp code, cut from the built slot 6, on the sequence A, B, A, B, B, A, C, B, A. ALL PASS (`S7\t211.txt`): the Mixin cache is deleted only for a build not among the last 2.

## 4. Mid-compile resume (conductor ask): what is possible

- The client weave (setup and apply loops, `ye()` per target class) runs in one synchronous job with no `await`. While it runs, IndexedDB cannot commit anything, and the page cannot paint a counter. So "cache per class as it goes" and "N/1348" cannot take effect before the weave ends, unless the weave is split into async chunks. That is an engine change across Sponge Mixin's call chain, and it cannot be checked statically. Not done.
- What already holds: the weave's result is saved right when it ends (`Ie(!0)`). A reload after the `[mods] client mixin timing` line resumes with about 78% of classes reused (1049/1348). The unpacked mod engine (`engine2` keys) is reused too (`warm-boot mod engine hit`).
- With 211, a switch to the other preview file no longer deletes that saved work.
- Cost of a reload before the weave ends, on our PC: up to 34 s of compile. At Chromebook speed, up to about 5 minutes (S6: 315 s cold at 4x).

## 5. Not done, for a source-build task (needs Webcraft's Java, cannot be a recipe)

1. **Remove pass 2 (the biggest every-start item: 66-78 s on our PC, about 4 minutes at Chromebook speed).** Hand the mods' block and item registrations to the game before Minecraft starts pass 1. That means calling `WebModDynamicRegistry.drainAndRegisterFromBridge(false)` and the extracted-pack selection before the first `reloadResources` is created, so pass 1 includes them and `blocksOrItemsGrew` is false later. Together with A11's patch 190 (packs folded into the first load), a start then does one resource load. 212's Console lines show whether the registrations exist before pass 1 starts (if the first `[S7-212]` line comes after `Reloading ResourceManager`, the mods register late and the drain has to wait for their init instead).
2. **Lithium's 28,000 NPEs** (S6 section 3): about 15-25 s every start on the Lithium copy.
3. **Split the weave into async chunks**, for a live N/total counter and true mid-weave resume (section 4).

## 6. Build (b93-4), done about 11:09 AM PST

b93-4 = B93-3's inputs (`B93-3\recipes` / `B93-3\recipesL`, B93-3's port order: `B93-3\ports\*`, `B90-beta90\p1\ports\*`, `P90-4`), plus `S7\recipes\210..212` after them.
Command: `python B93-3\tools\build93_3.py <B93-3 recipe dir> <out> S7\recipes`, with `B90_TAG=B93-4` / `B93-4L`. Logs: `S7\p4\build.log`, `S7\p4L\build.log`.

| file | bytes | sha256 |
|---|---|---|
| `C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b93-4.html` | 134,965,313 | `172CC40B94CDB8669C365CBD8BCAC3177D27BDFF3DD549AB6D441ED66A95F1D4` |
| `C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b93-4-lithium.html` | 134,966,673 | `251B55DA5013B71A34156E0952F0BE23BDD2F8E6DD5A21E789BDFA635840845A` |
| `C:\Users\JJ\Desktop\Webcraft\v31-preview-b93-4-WHAT-TO-TEST.txt` | 25,417 | first check: time from page open to the OneClient lobby, first start and after F5, with the new stage and pass lines; then the file-switch check (211); then the "no more than 2 reloads before the menu" warning; then b93-3's checklist unchanged |

| check | b93-4 | b93-4-lithium |
|---|---|---|
| build rc | 0 | 0 |
| recipe entries ok / FAIL / skip | 157 / 0 / 1 (`S1-023`, replaced by beta.93's own code, as in b93-2/b93-3) | 158 / 0 / 1 |
| S7 entries | all 6 `exact` (210 x1 + x2, 211 x1 x3, 212 x1) | same |
| B93-3's 4 entries | all `exact x1` | same |
| syntax check (node --check) | `ok 10 scripts` | `ok 10 scripts` |
| ports | 643 (same as b93-3) | 643 |
| diff of every extracted script vs b93-3-lithium | | only `boot\slot4` (210), `boot\slot6` (211), `jvm\js_bridge.js` (212) and `jvm\js_translator.js` (211's prune limit; +2 bytes from the longer cache tag) differ |
| `t210.js` replay on b93-4-lithium's own slot 4 (`S7\t210-b93-4L-chk1.txt`) | | phases and both passes, first start and F5, as in section 3 |
| `t211.js` on b93-4-lithium's own slot 6 (`S7\t211-b93-4L.txt`) | | ALL PASS |

Baseline: b93-3 is the first beta.93 build that compiles PolyPlus and Polydium again. So JJ's b93-2 time is not a fair baseline. Compare b93-4 against b93-3. They are the same build apart from the 3 S7 recipes, so on one file the start-up time should be the same. 211 saves time only on a switch between the two b93-4 files, and 210 and 212 only add text.
## Not run / untested

- No browser run. No log shows 210's note or 211's kept cache in a real page. The b93 timings above come from b90-4/b90-5 runs; JJ's b93-2 start refused PolyPlus, Polydium and 4 more mods (the regression B93-3 fixes), so his timing is lower than a real 140-mod start.
- 211 has a risk: if two kept builds' Mixin caches together exceed the browser's storage share, IndexedDB refuses a save (`[mods] Could not save Mixin cache`), and that start then works cold, as now.
