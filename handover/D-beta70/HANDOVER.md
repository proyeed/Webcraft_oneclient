# Task D hand-over: v29's fixes on Webcraft beta.70 (webcraft-v30.html)

Paths: `WORK` = `C:\Users\JJ\Documents\Codex\2026-12-08\con\work`, `OUT` = `C:\Users\JJ\Documents\Codex\2026-12-08\con\outputs`.

## Result
- **v30** = `C:\Users\JJ\Desktop\Webcraft\webcraft-v30.html` (copy of `OUT\D-v30a.html`, 131,245,658 bytes, sha256 75dc7ac95463cb09...).
  - `webcraft-version` meta: `26.3.3-beta.70`. beta.70 is still the newest beta on the OTA manifest (checked 14:20).
  - cache key `87e8f83f94c48d40d809d94094825320_f15f73e48953a195_sound` (recomputed, see below).
- **Stock beta.70** = `OUT\D-webcraft-26.3.3-beta.70.html`: beta.69 HTML + the 9 changed chunks from `https://chiikabu.moe/dl/ota/` (p-boot, p-engine, p-engine-classes, p-engine-table, p-engine-wasm, p-jvm, p-ppmd, p-rest, p-wasm; each sha256-checked against the signed manifest). Its `webcraft-version`, `minecraft-build`, `minecraft-cache-key` and `webcraft-ota-hashes` metas are the manifest's, and the builder checks every chunk hash and that the recomputed cache key equals the manifest's `cacheKey`.
  - Cache-key formula (verified on beta.69 and beta.70): `<engine key>_` + `sha256(p-rest + p-ppmd + p-limg + p-jvm)[:16]` + `_sound`.
- **Re-apply on beta.69** = `OUT\D-reapply-b69.html` (all 39 recipes applied, syntax check ok; not browser-tested).

## What v29 changed, and where it lives now
v29 differed from stock beta.54 in five places, not four: js_all members `js_translator.js`, `js_boot_main.js`, `runtime.js`, `js_modrinth.js`, **and p-boot slot 5 (the OpenAL script)**. `js_bridge.js` and everything else were unchanged. In beta.69+, the translator is in `p-jvm` (MCDC001 + u32 raw length + u32 compressed length + raw deflate of an MCXZ001 archive).

All of it is now 433 source-port entries + 39 recipes (`recipes\010-v29-hooks.json`, `recipes\020-updater-off.json`):
- Translator (25 recipes): device-class relocations, legacy input map + RedstoneWireBlock / DynamicUniforms / ProfileResult renames, wWaypoints GuiGraphics guard, GPU relocations + port table + class-load hook at the start of the class remapper (`function Ie` in beta.70, `Se` in beta.54), remap triggers, `webcraftSourcePort` for jar entries (`xt`), arraylength NPE message with class.method and pc, `webcraft.rsls.sources` -> OpenAL pool size, interfaces are not peer classes, bootstrap redirect log, BindGroupLayout.withSampler / Window.isFullscreen / legacy key shims (two copies each), mixin-config filter (lenient JSON, Ixeris / Polydium / RSLS / ImmediatelyFast mixins left out), access-widener renames, Ixeris allowed, server-side jar plan, Kotlin static entrypoints, mixin cache keys (now `v30-<hash>-v15:` / `-v16:`).
- `js_boot_main.js` (3): staged integrated-server start, stale asset-recovery cleanup, deferred TeaVM load + asset snapshot.
- `runtime.js` (2): TeaVM JSBody bodies fall back to the asset snapshot (see assets_index below). I added a counter `globalThis.__webcraftAssetBodyRepairs`.
- `js_modrinth.js` (2): 1 GB size limits, Ixeris allowed.
- boot slot 5 (4): `WebcraftOpenAL.sourceCapacity` / `configureSources` and the source cap.
- 5 of v29's 438 port entries share their `original` with an earlier entry; v29's loader always used the first one, so the script drops the later duplicates (433 kept, same behaviour).
- **Check that the port is faithful:** `tools\backcheck.py` applies the beta.70 recipes back onto stock beta.54 (fuzzy renaming) and diffs against v29. Translator: 1 remaining difference (the cache-key text, intended). js_modrinth: 0. js_boot_main: 2 (the asset-recovery block moved to the top of bootMain, intended). runtime: the added counter only.

## Auto-update is off (3 edits)
1. Inline boot script (the one containing `webcraft.ota.pendingBoot`): `"file:"!==location.protocol||...` becomes `!0||"file:"!==location.protocol||...`. The page never reads stored OTA chunks from IndexedDB `webcraft_ota_v1`, so even an OTA that stock Webcraft already downloaded into JJ's profile cannot replace the patched translator on reload.
2. `js_updater.js` `function D()` (can update in place) returns false.
3. `js_updater.js` `function z()` (update check) returns "no update" without fetching, so no prompt offers to replace the file with stock.

## Test counts (all 140 jars, headless Chrome, `tools\kiro-D-run.py`)
| build | records | mod-errors screen | GUI check |
|---|---|---|---|
| v29 | 141: 94 active, 43 partial, 4 error (47 mods listed with errors) | "12 Mod Errors" | buttons drawn (`OUT\D-v29-all-errors.png`) |
| v30a | 141: 94 active, 43 partial, 4 error (same 47 mods) | "12 Mod Errors" | `kiro-gui-check.py`: GUI buttons=0.86 (`OUT\D-v30a-all-errors.png`) |
The 4 errors are Sodium, Sodium Extra, Iris and Sodium Shadowy Path Blocks (refused by design). Title screen after Done: `OUT\D-v30a-w1-title.png`.

## World
- With no mods, v30a creates a new world and is in-game in about 4 s (`OUT\D-v30a-nomods-world.png`).
- With 140 jars, **Create New World is refused by PolyCompose** in both v29 and v30: `[mod:PolyCompose/Compose] Refusing to open CreateWorldShell: The UI can't start: this Java runtime has no working AWT support.` and the game goes back to the title screen (v30: D-v30a-w5 log; v29: B2's `logs\B-v29base-world.log` and my D-p3 run). This is task A's AWT problem, not a v30 regression.
- A world created by v30 without mods, then opened with 140 jars: v29 lists it (`OUT\D-p3-v29-worlds.png`). v29 (`OUT\D-p4-v29-world-a.png`, 240 s) and v30 (`OUT\D-p3-v30-world1.png` / `-world2.png`, 300 s+) both stop at "Loading terrain..." at the same point, with Polytone's load_fail toast. **Same stall in v29, so it is not a v30 regression.** The conductor is moving it to its own task.
- Headless v29 (beta.54) cannot create even a vanilla world: it hangs on "Loading World List" (`OUT\D-p2-v29-world.png`). That is why my profile test uses a world created by v30.

## JJ's v29 data in v30 (one persistent profile, file:// origin)
- D-p2: 140 jars in IndexedDB `minecraft_web263`; v29 loads them (141 records), then v30a in the same profile loads the same 141 records (94/43/4) with no re-seeding.
- D-p3: world "New World" saved in the shared profile is listed by v29 and then by v30 after v29 has opened it (`OUT\D-p3-v29-worlds.png`, `OUT\D-p3-v30-worlds.png`). Worlds are not in the `minecraft_web263` `files` store (my `saves` probe found none there); they live in the bridge's VFS DB (`minecraft_web_jvm_vfs_v1`), whose name is the same in beta.54 and beta.70.
- Not shown: a world *created by v29*, because headless v29 cannot create one (see above).

## assets_index.json unavailable
- **Codex's fix is the `runtime.js` change plus `js_boot_main.js` hunks 2-5.** The boot keeps a snapshot of the asset index and asset bytes (`__minecraftModAssetSnapshot`). The TeaVM JSBody functions that read `__minecraftAssetsIndex` / `__minecraftAssetsBinRaw` / the extra assets fall back to it after the boot code has released those globals. Then `repairAssetRecovery` removes old "assets_index.json unavailable" entries from the mod recovery session, so mods that were switched off for that reason come back.
- **Reproduced:** in one persistent profile (D-persist run): v29 -> 0 errors, **stock beta.70 -> 3 "assets_index.json unavailable"**, v30a -> 0. Stock beta.70 lacks the fix, so JJ's error on stock beta.69 is expected.
- Side effect seen in that run: after stock beta.70 failed, v30a showed 140 records instead of 141. Stock's recovery had switched one mod off, and the cleanup only runs once per browser tab session (flag `webcraft.offlineAssetsRepair.beta54` in sessionStorage, set when v29 ran in the same tab). In a fresh tab the cleanup runs again. In D-p2 (no stock in between) v30a had 141 records.

## Re-apply script
`tools\reapply.py STOCK.html OUT.html --recipes recipes\010-v29-hooks.json --recipes recipes\020-updater-off.json --ports ports --gpu gpu-relocations.json --tag v30 [--dump DIR] [--dry-run]`
- Needs python, node (for `node --check` and the PPMd decoder), `WORK\webcraft-cap` (minecraft_xz.py, ppmd7.exe).
- Ports: every `*.json` under each `--ports` dir; each file holds one entry `{original, ported, length, name}` or a list of them. Other tasks' entry files can be dropped in as they are. The length is checked against the decoded original.
- Recipes: target `jvm:<member>`, `js_all:<member>`, `boot:<slot>` or `inline:<marker>`. Each anchor is matched exactly first. If that fails, it is matched with every short identifier treated as a renamable wildcard, and the replacement is renamed to match. `binds` resolve identifiers used only in the replacement. `regex` recipes cover version-numbered text. Placeholders: `@@PORT_BLOCK@@`, `@@CACHE_TAG@@`.
- After patching, the script runs `node --check` on every changed script, then repacks p-jvm / p-ppmd / p-boot / inline and recomputes `webcraft-ota-hashes` and `minecraft-cache-key`.
- Runs: beta.70 -> 39/39 exact. beta.69 -> 39/39 (11 fuzzy with renames, for example `Ie->ye`, `cr->fr`, `Vo->Ao`, `Xl->ts`). Logs: `D-tools\reapply-b69.log`.
- To add a hook: append a recipe (anchor + replacement in the newest beta's code) to a recipes file. For a new beta: `fetch70.py` / `build_stock70.py` (manifest -> stock HTML), then `reapply.py`.

## Commands
- Stock HTML: `python tools\build_stock70.py <beta.69.html> ota-manifest.json b70-chunks OUT\D-webcraft-26.3.3-beta.70.html`
- Full-pack mod-errors test: `python tools\locked.py python tools\kiro-D-run.py OUT\D-v30a.html --all wait:WebModErrorsScreen:420 sleep:15 records shot:errors`, then `python WORK\webcraft-D\kiro-gui-check.py OUT\D-v30a-all-errors.png`
- Click path (1000x680): Done 858,641 (v30; v29's 3-button row: 738,641), Singleplayer 500,285, Create New World 657,595, Create 341,647, first world entry 500,135, Play Selected World 341,595.
- `locked.py` waits for 4.5 GB free, lets processes already waiting for the lock go first, and keeps the lock free for 2 minutes after each step. Not done yet: the new ` pid=<N>` field in the lock line. Add it before the next take.

## Not carried over / not checked
- Nothing from v29 was left out.
- Not checked: v30 in JJ's own Chrome; the beta.69 re-apply build in a browser; whether the GPU relocations and port entries still fit every beta.70 engine class (the full-pack counts are identical to v29, which suggests they do); a world created with mods (blocked by PolyCompose/AWT); getting past "Loading terrain" with 140 jars (stalls in v29 too).
- Tools and recipes are also copied into `WORK\webcraft-D` (`v30-recipes`, `v30-ports`, `v30-gpu-relocations.json`).
