# S9: the third full resource load in C8's run, and the beta.93 source build for S8's patch 190 (item it_d167a047)

Written 2026-12-27 about 12:05 PM PST. `S9` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\S9-b93-join-reload`, `CW` = `C:\Users\JJ\Documents\Codex\2026-12-08\con\work`. Static only (JJ is online and the only tester).

## 1. Answer

- **The third load is not a server join.** In C8's run it happens because C8's test driver opened Options > Resource Packs (the Packed Packs screen) and pressed Escape. That was C8's Packed Packs check, before it joined the server.
- **No kept 140-jar run on beta.90 shows any resource load at or after a server join.** That covers M1's multiplayer soak m1b90c and C8's b90a/c8r/c8s/c8t/sub-* runs. So JJ pays nothing at join for this.
- **Closing the Resource Packs screen without changing anything still reloads everything (about 60 s).** That is avoidable work. Its exact cause (which list differs) cannot be read from the kept logs, because the driver cut every `Reloading ResourceManager:` line at about 1010 characters.
  - I did not write a blind fix. Recipe 214 logs exactly what changes, so JJ's first visit to that screen gives the reason. The fix follows from it (section 3).
- The beta.93 source build for S8's 190 is ready to start: script, commands, RAM and time are in section 4.

## 2. Evidence

**Where the third load comes from** (`S9\tools\reloads.py` lists every `Reloading ResourceManager:` with the nearest test-driver action, pack screen, extraction or join before it; output `S9\reloads-1.txt`):

| run (beta.90, 140 jars) | load 1 | load 2 | load 3 | server join |
|---|---|---|---|---|
| `CW\webcraft-C\logs\C2-b90c8t-all.log` | line 1834 (first load) | 6605, right after `boot: ... title 190.0s` (Webcraft's pack pass, S8) | **15698**, after the driver's `clicked 342.0 345.0` on Options (14368) -> screen `io/github/fishstiz/packed_packs/gui/screens/PackedPacksScreen` (14678), shots pk3/pk9, then **`key Escape` (15316)** -> `[ESF] Resetting sound context`, `[EMF] Clearing data for reload` (15506-15507) | line 21354 (after all 3) |
| `C2-b90a-all.log` | 1828 | 6707 (title 186.6 s) | **17516**, after PackedPacksScreen + `key Escape` (17122) | 23545 |
| `C2-b90c8t-sub-halfB.log` | 1306 | 5261 | **8983**, after PackedPacksScreen + `key Escape` (8709) | 12339 |
| `CW\webcraft-M1\logs\m1b90c.console.log` (M1's 7.5 min multiplayer soak, b90-3) | 1836 | 7169 (title 186.8 s) | none | 18624, **no load after it** |

The scan behind it (every log over 200 KB from the last 3 days under `webcraft-goal` and `CW`): of 40 logs with a world join (`level=true player=true`), every beta.90 run has **0** resource loads after the join. The only "after join" loads are in older runs:
- `E-fb5` (Dec 25, beta.70): page reboots and `Resource reload failed, restoring` x5, the beta.70 ShaderManager chain that S4's recipe 140 fixed.
- `a4m9`: a second page boot (`[b1]`).
- `m1c3` (beta.70 M1-s1 build) has a third load before join with `Reload listener ... ShaderManager failed`, the same old chain.

**Join path in the beta.93 source (ace3e3b) can reload, but does not in these runs:**
- `WebMods.onClientTick` (WebMods.java 946-987) calls `drainClientDynamicRegistryAndRefreshAttrPacks()` on world join.
- That function (6873) schedules a reload only when the drain registers more blocks or items (`blocksOrItemsGrew`).
- In the runs above no load follows a join, so with this pack nothing is registered late at join. S7's 212 line (`[S7-212] mod registrations handed to the game`) shows it in JJ's own run, if it ever does.

**Why closing the pack screen reloads:**
- Packed Packs 2.4.0 (decompiled, `C:\Users\JJ\Desktop\OneClient_Decompile\decompiled_src\packed_packs-fabric-2.4.0+26.2`):
  - `PackedPacksScreen.onClose()` (570-573) calls `context.commit()` whenever its "apply on close" setting is on (the default).
  - `commit()` (`PackedPacksContext` 173) calls `store.savePacksToRepository()`, which calls `repository.setSelected(packIds from its own tree, reversed)` (`PackNodeRepository` 439), then `args.output().accept(repo)`. That is vanilla `OptionsScreen.applyPacks`, then `Options.updateResourcePacks`.
- Webcraft's `Options.updateResourcePacks` (beta.93 `patches/port263/net/minecraft/client/Options.json` offsets 58482-59003) reloads when `packsChanged`:
  - `packsChanged = web263PacksChanged.test(old,new) || (!newPacks.equals(oldPacks) && !implicitVanillaOnly)`.
  - `WebPacks.selectionChanged` (WebPacks.java 409) only counts user packs that changed on disk. `removableFileName` excludes `__mcweb_mod_` packs.
- So with nothing touched, the reload means Packed Packs' list is **not equal** to the saved one: different content (a pack dropped or added, for example one of the 4 hidden `__mcweb_mod_` packs) or a different order. Webcraft hides those 4 packs in the vanilla pack screen (`PackSelectionScreen.json` `isInternalModAssetPack`), but Packed Packs builds its own screen.
- The kept logs cut both lists at about 1010 characters (`[1012, 1012, 1012]` line lengths in c8t, b90a, halfB). So which of these it is cannot be told from them.

## 3. Fix files (order: after S8's set, that is `... S7\recipes, [L1\recipes], S8\recipes, S9\recipes`)

- `S9\recipes\214-S9-log-pack-list-changes.json` (boot:4, 1 entry; generator `S9\tools\mk_s9.py`).
  - When Minecraft saves options.txt (`localStorage` `mc:/options.txt`) with a `resourcePacks` list unlike the last one seen (page open or the last save), it logs `[S9-214] options.txt resourcePacks changed (N -> M): added [...], removed [...]`, or `same packs in a new order: [...]`.
  - `updateResourcePacks` saves exactly when it decides to reload, so this names the reason of every pack-screen reload.
  - Logging only: setItem's value and return pass through (it chains with S8's 213 wrapper).
- Checks:
  - Dry run on b93-5-lithium's full set plus 214 (`S9\dry-on-b93-5L.txt`): 164 recipes, `S8-213` and `S9-214` both `exact x1`, 0 FAIL (1 skip, S1-023 as before), `ok 10 scripts`.
  - `S9\tools\t214.js` on the dry-run's built slot 4 (`S9\t214.txt`): ALL PASS (nothing at open, same list, order only, removed, added, other key).
  - S8's `t213.js` now reads 214's lines too, because 214 sits inside the slice that test cuts out, so 3 of its checks count extra lines. 213's own lines are unchanged.
- **No behaviour fix yet, on purpose.** The two candidate fixes differ:
  - If it is order: make Webcraft's `packsChanged` ignore a pure reorder of identical packs only when Packed Packs reports no change. That needs care, since order is real data.
  - If Packed Packs drops or re-adds the 4 hidden packs: keep them in Packed Packs' tree.
  - Guessing would risk dropping packs. 214 tells which one from one visit to the screen.
- What JJ would do (for the conductor's checklist): open Options > Resource Packs, press Escape without changing anything, then copy the `[S9-214]` line and the count of `Reloading ResourceManager` lines.

## 4. The beta.93 source build for S8's patch 190 (start it when JJ goes offline)

Where and how: **Windows, not WSL**, with the same portable toolchain that built beta.84 from source here.
- U1/U2/U3 used `CW\webcraft-U1\tools`: JDK 17.0.21.1+2, Node 24.24.0, Python 3.12.8 with numpy/pillow/brotli, Binaryen 134. Plus JDK 25 (`C:\Program Files\Eclipse Adoptium\jdk-25.0.5.8-hotspot`) and W3's Zig 0.17.1.
- Inputs: `CW\webcraft-U1\mcdir` (26.3 client jar) and `menv` (gamelibs, mixinlibs, fabric-api 0.169.0+26.3), all present.
- Measured on this PC for beta.84 (U1/U2/U3 hand-overs):

| step | peak RAM in use | time |
|---|---|---|
| pre (sources, jar, compiler) | 1-4 GB | 5.5 min first run (cold Gradle home), about 1 min warm |
| link (8192 MB TeaVM heap + wasm-opt -O3) | 11.7 GB | about 4.5 min |
| modlink (mod engine) | 12.3 GB | about 4 min |
| prepare | 3.5 GB | a few min |
| site + make_offline | 11.2 GB | about 4 min |
| **all** | **about 12.3 GB peak, so start at >= 12 GB free** | **about 30 min (U3: 29 min end to end)** |

Disk: about 5 GB (C: has about 890 GB free). The first checkout fetches the beta.93 blobs from GitHub, because the clone is partial (`blob:none`), so it needs network.

**Script:** `S9\tools\build93-src.py`. It is B88's `build-b88-src.py` (U3's `build-v31-src.py`) with `BASE = ace3e3b` and the clone `C:\Users\JJ\.kiro\crew\workspace\webcraft-b88-src` (it has `origin/main` with ace3e3b fetched).
- Steps: checkout, pre, link, modlink, prepare, site, out. Every heavy step runs through U1's `ulock.py` slots and stop rule.
- U3's recipes/hooks/inject steps are left out on purpose. This build is **stock beta.93 + 190**, and the recipes and ports are added afterwards by the normal recipe build, so every recipe applies as in b93-5.
- `python -m py_compile` passes and `--help` runs. **Not run.**

Commands (PowerShell, any folder):
```
python C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\S9-b93-join-reload\tools\build93-src.py
```
- Defaults: `--patch ...\S8-b93-one-reload\190-S8-fold-mod-packs-into-first-load.beta93.patch`, `--src C:\Users\JJ\.kiro\crew\workspace\webcraft-b93src` (a fresh worktree of ace3e3b, then the patch), `--out S9\build\src-b93-190-offline-sound.html`, `--link-mb 8192`.
- Resume with `--from STEP` or `--only STEP`.

Then put its engine into the stock page and run the normal b93 recipe build:
```
python C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\S9-b93-join-reload\tools\splice_engine.py C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B8-b93\build\stock-b93-ota.html C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\S9-b93-join-reload\build\src-b93-190-offline-sound.html C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\S9-b93-join-reload\build\stock-b93-190.html --report
```
- `--report` compares every payload chunk with stock's. Expected: `p-jvm`, `p-ppmd` and `p-boot` (the chunks our recipes patch) are **same**, and the engine chunks differ (`p-wasm`, `p-engine-wasm`, `p-engine-classes`, `p-engine-table`, `p-engine`).
- If a recipe-target chunk differs, the script stops: the toolchain did not reproduce the release's JS, and the result needs a manual diff first.
- Without `--report` it writes `stock-b93-190.html` with the differing non-JS chunks taken from the source build.
- Self-test: stock against itself reports all 15 chunks `same` (run here).

Then build the preview from that stock: B93-3's `build93_3.py` reads stock from `B8-b93\build\stock-b93-ota.html`, so use a copy of it with that path swapped for `S9\build\stock-b93-190.html`. Then:
`python <copy of build93_3.py> B93-3\recipesL <out> S7-b93-startup\recipes L1-lithium-blockinfo\recipes S8-b93-one-reload\recipes S9-b93-join-reload\recipes`, and the plain copy without L1.

Proof wanted after the build:
- On a **fresh** browser profile: one `Reloading ResourceManager` on the first start, and `[webmods] A11/S8: 4 extracted resource pack(s) in the first resource load (4 added to options.txt)`.
- `[S8-213] options.txt saved: ... 4 of them extracted mod pack(s)`.
- The same final pack list as pass 2 of b93-5.

## 5. Untested / risks

- Nothing here ran in a browser. "No load at server join" rests on beta.90 logs (M1's m1b90c soak, C8's b90 runs). There is no beta.93 multiplayer log yet.
- The pack-screen reload's cause (order or content) is open until 214's line is seen. It costs about 60 s each time JJ closes the Resource Packs screen, never at join.
- `build93-src.py` and `splice_engine.py` have not run against a real source build.
  - Assumption: a Java-only patch leaves the JS chunks byte-equal to the release. The script checks this and stops if it does not hold.
  - Assumption: beta.93's build steps and `prepare.py` arguments are unchanged from beta.84, as read from ace3e3b's `build.py` (`--link-memory-mb`, `--fast`, `--mod-engine`) and `scripts/mod_engine/README.md`.
- The partial clone needs network access for the first checkout.
