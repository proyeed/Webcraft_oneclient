# S8: one resource load per start on beta.93 (item it_457e7ec3)

Written 2026-12-27 about 11:35 AM PST. `S8` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\S8-b93-one-reload`. Static checks only; no browser run (JJ is online and the only tester).

## 1. Result in one paragraph

Pass 2 (the second full resource load, 66-78 s on our PC) has two causes:
- **Every start after the first: Options.save failing.** Recipe C8 102 has already fixed this, and it has been in every preview since b90-6, b93-x included. So from the second start on, b93 builds should already do one load. This is untested on beta.93.
- **The very first start in a fresh profile: the packs are extracted after pass 1 starts.** This needs Webcraft's Java. Recipes only patch the page's JS, and this code is compiled into the engine wasm. I rebuilt A11's patch 190 for beta.93 as a source patch, `S8\190-S8-fold-mod-packs-into-first-load.beta93.patch`, with static checks. It is **not in b93-5**. It needs a Gradle/TeaVM source build of beta.93, which has never been run here. Earlier rules queue such builds for when JJ is offline.

b93-5 adds recipe 213, Console lines that prove the one-load start in JJ's run. The Lithium copy also gets L1's 220. My S7 hand-over said pass 2 runs "on every start". That was true for the b90-4/b90-5 logs it used, which predate 102. It is corrected here.

## 2. Evidence

**What pass 2 adds.** I diffed the full `Reloading ResourceManager:` pack lists in `handover\CHK-b90-4\logs\chk1.console.log` (first start + F5). Pass 1 has 189 packs. Pass 2 has 193, the same list plus exactly `file/__mcweb_mod_iris-fabric-1-11-4-mc26-2_assets.zip`, `..._sodium-extra-...`, `..._sodium-fabric-...` and `..._sodium-shadowy-path-blocks-...`. This holds on the first start and after F5, and the two pass-2 lists are identical, same order. These are Webcraft's extracted asset packs of the 4 mods that stay out. Webcraft loads their assets as stock Webcraft does.

**Why they are missing from pass 1 after F5: options.txt is never saved.**
- chk1 has 27 `[ERROR] minecraft - Failed to save options` lines. Every 140-jar log from b90-3 to b90-5 has them too (chk1, chk5, lo5*, lo6, P90-4 r1-r9, R010 r1-r10: 3 to 27 each).
- Stack offsets mapped on beta.90's engine wasm (`S8\tools\where.py`, S5's `wasmdis.py`, engine table method index):
  - `52448862` is method 42117 `net/minecraft/client/Options$3.writePrefix(Ljava/lang/String;)V`.
  - `45621144` is method 42124 `Options$3.lambda$process$1(..PrintWriter..)`.
  - `34271238` is `takeStackTrace`.
  - This is S5's finding: `val$writer` is a JS-side `PrintWriter` that the engine field refuses.
- The first save failure of each start is `RuntimeException: .for is not iterable`. That is S5-160's nest scan iterating `$`, which on beta.90+ is not the class map. C8's 102 (`for(const[nm,ci]of K)`) fixes it.
- C8's 140-jar run with 102 (`C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-C\logs\C2-b90c8t-all.log`) shows **0** `Failed to save options`, **0** `is not iterable`, and `[S5-160] net/minecraft/client/Options$3.val$writer is kept here; readers in its nest: ...writePrefix, ...process(..)`. All my chk logs predate 102.
- A kept test profile with a good save (`E-tools\prof-e9b`, Local Storage `000217.log`) holds `resourcePacks:["vanilla","file/__mcweb_mod_iris...","..._sodium-extra...","..._sodium...","..._sodium-shadowy..."]` and `incompatibleResourcePacks:[]` under `mc:/options.txt`. `OptionsStorage` (beta.93 source) keeps options.txt in localStorage `mc:` + path.
- Vanilla's `loadSelectedResourcePacks` keeps saved ids that exist. chk1 logs no `Removed resource pack file/__mcweb...` warning after F5. So once options.txt holds the 4 ids, pass 1 selects them.
- `syncExtractedResourcePacksInRepo` (WebMods 7126, ace3e3b) then finds `changed = false` and schedules nothing. Pack revision `ASSET_PACK_REVISION = 19` is the same in beta.90 and beta.93, so a new beta does not re-extract.
- b93-5 carries 160 (3 entries) and C8 102 (`exact x1`) in both copies (`S8\p5\build.log`, `S8\p5L\build.log`).

**Why the first start still has pass 2 (beta.93 source, ace3e3b):**
- `WebMain.boot` (290) calls `new Minecraft(..)`, whose constructor creates pass 1 (`ctor after loadPacks` at 57.6 s, `Reloading ResourceManager` at 58.0 s in chk1).
- Only after that does `WebPacks.install()` (311) run `WebMods.install()` -> `activateEnabledMods`. That extracts the 4 packs (chk1: `[webmods] extracted resource pack ...` x4 at 79.7 s, first start only, 0 after F5).
- `syncExtractedResourcePacksInRepo` sees them unselected while the overlay is up and sets `deferredResourcePackReloadNeeded`. `onClientTick` (1194-1200) then calls `mc.reloadResourcePacks()` after the title.

**The other trigger I named in S7 (block/item registry growth):** no evidence that it fires at start. The bridge queue (`ot._enqueueDynReg`, `qe.register` in js_bridge) is the JS-bridge registry stand-in. In both chk logs the pass-2 difference is the 4 packs only. S7's 212 line (`[S7-212] ...`) in JJ's run shows whether anything is queued.

## 3. The change

### 3a. Source patch (first start): `S8\190-S8-fold-mod-packs-into-first-load.beta93.patch` (6,243 bytes)
- This is A11's 190, rebuilt for beta.93. Worktree `C:\Users\JJ\.kiro\crew\workspace\webcraft-b93-s8` (branch `s8-one-reload` at ace3e3b, sparse: the 2 files).
- `WebMain.boot`: right after the first-run `options.txt` seed, before `new Minecraft(..)`, it calls `WebMods.foldExtractedPacksIntoFirstLoad(optionsFile)`.
- `WebMods.foldExtractedPacksIntoFirstLoad`:
  1. It reads the booted profile, the persisted state and the mod folder (`loadPersistedState`, `scanStorage(null)`).
  2. **Extraction** uses `activateEnabledMods`' rules: data/asset mods, and translated mods that are not deferred and not engine-loaded, when `needsResourcePackRefresh`/`needsDataPackRefresh` says so. It calls the same `extractModPacksInternal(mod, bytes, false)`.
  3. **Selection** uses `syncExtractedResourcePacksInRepo`'s own rule: every enabled mod with `extractedResourcePack != null && !engineLoadsPacksOf(mod)`. This is the change from A11's beta.88 version: A11 selected only the mods it extracted. Pass 2's 4 packs come from mods outside that set, so A11's version could have left pass 2 in place.
  4. It appends the ids to `resourcePacks` in options.txt, the way `sync` appends to the selected list, and writes through `OptionsStorage`. It logs `[webmods] A11/S8: N extracted resource pack(s) in the first resource load (M added to options.txt)`. Errors are caught and logged, and `install()` then works as before.
- Effect: pass 1 already lists the 4 packs. `install()` finds them extracted (no refresh) and selected (`changed = false`), so nothing is scheduled. Pass 1 loads the same packs pass 2 loads today: nothing skipped, no model missing.
- Checks:
  - `git apply --check` on clean ace3e3b: rc 0. `git apply --reverse --check` on the patched tree: rc 0.
  - `javac -proc:none` on the patched `WebMods.java` + `WebMain.java` without a classpath (`S8\javac.txt`): no syntax error. Inside the new method, every error is a missing external symbol (`WebSaves`, `OptionsStorage`, `JsonArray`/`JsonElement`/`JsonParser`, `ModJarInspector`). The call in WebMain resolves.
- Not run: Gradle/TeaVM link and any browser start.
- **To ship it:** apply it on a beta.93 source tree and run the source build (TeaVM link) the way B88's queued source build is planned. That build is CPU- and RAM-heavy, so it should run when JJ is offline.

### 3b. Recipe in b93-5: `S8\recipes\213-S8-log-saved-pack-list.json` (boot:4, 1 entry)
- At page open it logs `[S8-213] options.txt at page open: N resource pack(s), K of them extracted mod pack(s)` (or `not saved yet (first start)`).
- When Minecraft saves options.txt with a different pack list, it logs `[S8-213] options.txt saved: ...`. It wraps `Storage.prototype.setItem` for the key `mc:/options.txt` only. The value and the return value pass through unchanged.
- Generator `S8\tools\mk_s8.py`. Test `S8\tools\t213.js` on the built slot 4 (`S8\t213.txt`): ALL PASS (first start, a save, the same list again, 4 mod packs, other keys, a later start).

## 4. b93-5 build checks

Inputs: b93-4's (B93-3 recipes/recipesL + B93-3 port order + `S7\recipes`), plus `S8\recipes`. The Lithium copy also gets `L1-lithium-blockinfo\recipes` (conductor, about 11:30), placed after `B93-3\recipesL` and `S7\recipes`, as L1 section 2 says.
L2 (`handover\L2-early-ctor-plain`) has no HANDOVER.md yet, so b93-5 is built **without** L2.
Command: `python B93-3\tools\build93_3.py <B93-3\recipes | recipesL> <out> S7-b93-startup\recipes [L1-lithium-blockinfo\recipes] S8-b93-one-reload\recipes` (`B90_TAG=B93-5` / `B93-5L`).

| | b93-5 | b93-5-lithium |
|---|---|---|
| file | `C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b93-5.html` | `C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b93-5-lithium.html` |
| bytes | 134,965,765 | 134,967,305 |
| sha256 | `8F5E0C74A341B54A523CAA63150B650AE89F172090DD0E209E172F007C9849F4` | `6929CC8A5A5EADEDFC67C0FFB2ACB4DFFBEF466A83C5FBC9A00B0B83503C8528` |
| build rc | 0 | 0 |
| recipe entries ok / FAIL / skip | 158 / 0 / 1 (`S1-023`, replaced by beta.93's own code) | 162 / 0 / 1 (same) |
| S8-213 | `exact x1` | `exact x1` |
| L1 220 (3 entries) | not added (would FAIL: no 097 in the plain set) | all `exact x1`; 097 `E-early-ctor-weave` `fuzzy x1` as in b93-3 |
| 160 + C8 102 (options save fix) | all 4 `ok` | all 4 `ok` |
| ports | 643 | 643 |
| syntax check | `ok 10 scripts` | `ok 10 scripts` |
| logs | `S8\p5\build.log` | `S8\p5L\build.log` |

Checklist: `C:\Users\JJ\Desktop\Webcraft\v31-preview-b93-5-WHAT-TO-TEST.txt`. It covers: one pass after F5, the `[S8-213]` lines, no `Failed to save options`, the `[E-010]` lines in the Lithium copy, then b93-4's checklist.

## 5. Expected time saved

- **Every start after the first** (already in b93-x through 102): pass 2 is gone. On our PC that is 66-78 s (chk1/chk5 pass-2 lengths), and pass 2 ended 70 s before the lobby on F5 (231 s -> about 160 s to the lobby). At Chromebook speed (S6's 4x) about 4 minutes. The bar no longer drops back to 0 after F5.
- **First start in a fresh profile:** the same saving once the source patch is built in. Until then, the first start still runs pass 2 once, and later starts do not.
- JJ's own profile already holds the 4 extracted packs from earlier previews. So with saves working, his starts should already be single-pass, unless his options.txt lost them. `[S8-213] ... at page open` shows which case he is in.

## 6. Untested / risks

- No browser run of b93-5, and no beta.93 log at all. The single-pass claim for later starts rests on C8's b90 run (saves work with 102) plus the code path. A beta.93 F5 log with 1 `Reloading ResourceManager` and 0 `Failed to save options` would prove it.
- The source patch is not built or linked. `scanStorage` running once before `install()` is A11's reading (same calls `install()` makes).
- C8's b90c8t run also shows a third full resource load later in the session (59.9 s; its log has no timestamps, so I can't tell whether it is world join). Its trigger is not found. It is not part of start-up, but a world-join reload would matter for multiplayer. It is the next thing to look at, with 212's lines.
- L2 not included (not ready).
