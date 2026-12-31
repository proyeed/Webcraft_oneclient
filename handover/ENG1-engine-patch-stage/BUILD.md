# ENG1: how to run the engine source build from the staged tree (only when JJ is offline)

`E` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\ENG1-engine-patch-stage`, `H` = `...\webcraft-goal\handover`.

- Staged tree: `E\src`, a git worktree of `webcraft-b88-src` (detached at `ace3e3b`, Release 26.3.3-beta.93) with the uncommitted changes listed in HANDOVER.md section 1.
- All of those changes are in one patch: `E\patches\ENG1-engine.patch`, **71,333 bytes, sha256 `D3C22ECE755E5FFF8C2ABA857F4BD9845A9478E4873F4D988F882988ADB98AAA`** (since INT1, 2026-12-28; it now also holds RL2, see below). The ENG2 version before RL2 was 60,888 bytes, sha256 `2047D3C0928E0196E148AB55FD7AF43E62A06C91021766AADC65D5A14AC2BB6C`; a backup is in `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\INT1-b93-35-stage\backup\ENG1`.
- **Patch order inside the tree (11 files):** 190 (WebMain, WebMods) -> FB2 (3 port263 edits + manifest) -> FB3 (EntityRenderDispatcher edit + manifest) -> FB5/ENG2 (WebMixin) -> S34 (ModJarInspector) -> **RL2** (WebSaves, WebMods, ModJarInspector, new StoredModWrites). RL2 must come after S34 and 190: its base hashes are the S34 `ModJarInspector.java` (`7E8C2952...4709`), the 190 `WebMods.java` (`26EF0DD0...BB33`) and the stock `WebSaves.java` (`E6223D56...71AE6`). The combined patch is one `git diff`, so a fresh checkout applies it in one step.
- **RL2 (2026-12-28, folded in by INT1):** `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\RL2-first-resource-load\RL2-stored-inspect.patch` (sha256 `CE46F7DEA7546EDD5E791356550F0417963D575A7C8EE149476B33A2BCC565CF`). `ModJarInspector.inspectStored` + `StoredModWrites`: install()'s `scanStorage` reuses the fold's inspect result for each stored jar when no write reached `/config/mods` in between. It saves about 1 s of pass 1 (estimate). Proof and checks: `handover\RL2-first-resource-load\HANDOVER.md`; INT1's rerun on this tree: `handover\INT1-b93-35-stage\HANDOVER.md`. Staged file sha256: `WebSaves.java` `A1173BCA...50AFA`, `mods\WebMods.java` `8695259E...B24C`, `mods\ModJarInspector.java` `5CE44A6E...CEF62`, `mods\StoredModWrites.java` (new, `git add -N` in the worktree so `git diff` includes it) `B84F9B38...F8DE`. It changes no Mojang twin, so `patches\manifest.json` and `DATA_PACK_REVISION` / `ASSET_PACK_REVISION` are unchanged, and no `@JSBody` is added. Browser check (later): the pass-1 `WebMods.scanStorage` falls from about 1.4 s to about 0.1 s in a profile, and the `[webmods] installed (...)` line is unchanged.
- **Checksums the build verifies:** only the `sources` step's `patches\manifest.json` sha256 per generated port source (unchanged by RL2), and the `checkout` step's `git apply --check --reverse` of `ENG1-engine.patch`. Note: that reverse check also passes with the older 60,888-byte patch, because RL2's hunks do not overlap it, so it does not prove the tree holds RL2. Check by hash instead: `Get-FileHash E\patches\ENG1-engine.patch` must print `D3C22ECE...8AAA`, and `git -C E\src diff --output=<tmp>` must give the same sha256.
- The build script's docstring still lists "190 + FB2 + FB3 + FB5 + S34"; its code takes whatever `ENG1-engine.patch` holds, so it was not edited.
- **ENG2 (2026-12-28):** `WebMixin.java` now carries FB5 fix C with ENG2's fail-safe (`C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\ENG2-fb5-failsafe\HANDOVER.md`). Only the WebMixin section of the patch changed; the other 8 file sections are byte-identical to ENG1's patch (`56FC76CE...A528`, backup in `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\ENG2-fb5-failsafe\backup`).
- The build script is `E\tools\build93-src-eng1.py`. It is SRC3's `build93-src.py` with only 4 default paths changed (`--patch`, `--src`, `--out`, and the output folder `S9` = `E`). The steps, memory slots and test-browser wait are unchanged.

## Memory and time (SRC3's measured run of the same steps, `H\SRC3-b93-source-190\HANDOVER.md` section 3)

| step | peak (ulock) | time on SRC3's run |
|---|---|---|
| pre (sources, jar, compiler) | 5.0 GB | about 6.5 min (fresh worktree, so this is a cold run again) |
| link (8192 MB + wasm-opt -O3) | **13.8 GB** | 6 min |
| modlink (mod engine, gradle) | **13.3 GB** | 4 min |
| prepare (mod engine packs, builds mixin-classes.zip with FB5's WebMixin) | 4.3 GB | 3.5 min |
| package (release path, Brotli 11) | 11.8 GB | about 8 min |

- Plan for **about 14 GB free** at the link and modlink steps, and about 75 minutes in total, plus waits.
- The heavy steps take U1's `ulock.py` slot (8, 10 or 12 GB free) and wait while any Webcraft test browser runs, as SRC3's did. So run no test browser while it builds.
- Disk: about 4 GB for `E\src\build`, `site` and `dist`. C: has about 900 GB free.

## Commands (PowerShell, any folder)

```
# 0. check the staged tree still holds exactly the patch (takes 1 s; must print "holds ENG1-engine.patch")
python C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\ENG1-engine-patch-stage\tools\build93-src-eng1.py --only checkout

# 1. the full build: pre, link, modlink, prepare, package, out (about 75 min, 14 GB peak)
python C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\ENG1-engine-patch-stage\tools\build93-src-eng1.py --from pre *> C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\ENG1-engine-patch-stage\logs\src-all.log
```

- If a step fails, rerun from that step with `--from <step>`. The steps are `pre`, `link`, `modlink`, `prepare`, `package` and `out`.
- Output: `E\build\src-b93-eng1-offline-sound.html`.
- What the `sources` step will do with the staged files: it regenerates the 4 port sources from `build\raw` and checks each one against `patches\manifest.json`. ENG1 updated the 4 manifest hashes (HANDOVER.md section 2). Expect no `patch for ... did not produce the expected source` error.

## After the build: checks before splicing (all offline, a few minutes)

1. **Port classes equal the proof classes.** Unzip `E\src\build\mod-engine\engine-classes.zip` (or read the `port/...` entries) and compare against `E\work\jc\out`. Use FB2's `cmpbody.py` on `hurtServer`, `explode`, `lambda$scheduleUnload$0`, `web263LoadRenderers` and `web263GetOrRefreshRenderer`. The engine build's javac reproduced the current bodies exactly in FB2's check, so expect `identical=True`. FB2 HANDOVER step 4: `javap -v` of `ServerLevel.explode` must have no `chop` frame after `explosion`.
2. **Mixin runner.** The 12 `net/minecraft/client/web/mixin/*` entries of the new `E\src\build\mod-engine\mixin-classes.zip` must equal `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\ENG2-fb5-failsafe\work\runner-eng2` byte for byte (ENG2's javac of the staged sources; `E\work\runner-stage` is the pre-ENG2 compile and now differs in `WebMixin.class` and `WebMixin$Errors.class`, the latter by line numbers only). ENG1's compile of the *original* sources matched the b93 zip 12/12, so the same must hold here.
3. **Harness rerun** on the built classes, as in HANDOVER.md section 3.3: point `FB5_ENGINE` at the built port classes, put `FB5_CPFIRST` on the new mixin runner, and run `E\tools\run5-eng1.py`. Expect `restored=null` for LivingEntity, ServerLevel, ChunkMap, NoiseBasedChunkGenerator (client and server) and EntityRenderDispatcher.
4. **RLD1 signature.** The new `classes263m.wasm` has new global indices. Rerun SRC3's offline test `H\SRC3-b93-source-190\tools\t397.js` (KiroCrew.exe with `ELECTRON_RUN_AS_NODE=1`) against the new boot chunk and engine. It must report `patched` once. If the signature is not found, recipe 396/397 needs a new signature, the same job SRC3 did for b93-23.

## Splice into the page line (makes the new hybrid stock)

```
python C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\ENG1-engine-patch-stage\tools\splice_hybrid_eng1.py ^
  C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B8-b93\build\stock-b93-ota.html ^
  C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\ENG1-engine-patch-stage\build\src-b93-eng1-offline-sound.html ^
  C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\ENG1-engine-patch-stage\src\site\wasm-gc ^
  C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\ENG1-engine-patch-stage\src\site\engine\mixin-classes.wcp.gz ^
  C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\ENG1-engine-patch-stage\build\stock-b93-eng1-hybrid.html
```

(In PowerShell, write it on one line or use a backtick in place of `^`.)

- This is SRC3's `splice_hybrid.py` with one addition: it also takes **`p-engine-mixins`**. FB5's fix C lives in `WebMixin.java`, which is compiled into `mixin-classes.zip`. The site step stages that zip as `site\engine\mixin-classes.wcp.gz`, and that file is page chunk `p-engine-mixins`.
- SRC3's splice kept the release's `p-engine-mixins`. It reported that chunk as "same", which was true while WebMixin was unchanged. Used with SRC3's original tool, **FB5 would silently not ship**.
- The tool asserts that the chunk equals the site file.
- **Dry run:** on SRC3's own inputs, this tool wrote a page byte-identical to SRC3's `stock-b93-190-hybrid.html` (sha256 `5EEE78C6...64E4`; log `E\logs\splice-dryrun.txt`). So the only change from SRC3's splice is the extra chunk.

## Fold into the next preview after b93-32

1. Take B32's `build.ps1`, plus whatever page recipes and ports the conductor folds into that preview (FB2 `ports` first in `B93_FIRST_PORTS`, FB3 `ports` and `ports-erd`, FB4, PX1, HOOK2 710 and so on, each by its own HANDOVER). Then set `$env:SRC3_STOCK = "...\ENG1-engine-patch-stage\build\stock-b93-eng1-hybrid.html"` in place of `SRC3-b93-source-190\build\stock-b93-190-hybrid.html`.
2. **Order rules:**
   - FB3's `ports-erd` (the fabric-rendering and modernfix EntityRenderDispatcher ports) goes in only on this new stock. On the old stock, modernfix's handler would hit a `HashMap` cast (FB3 section 1).
   - FB2's mod-side ports work on either stock.
   - FB5 is inside this stock, together with FB2's ServerLevel shape, as FB5 requires.
3. Expect the same recipe ok/FAIL/skip counts as the matching build on the old stock. Recipes that patch `boot:6` (RLD1 396/397) must still say `exact x1`; see check 4 above.
4. Browser test (later, when tests may run): use the Console lines in FB2 section 7, FB3, FB5 section 8 and S34 section 7. In short:
   - 0 `fit Mojang's bodies` lines for LivingEntity, ServerLevel, ChunkMap, NoiseBasedChunkGenerator and EntityRenderDispatcher;
   - no failure line for Lithium `no_air_counting.ServerLevelMixin`;
   - `ModJarInspector.extractBlockstatePropertiesRec` time near 0 in the profile;
   - pass-1 `WebMods.scanStorage` about 0.1 s instead of about 1.4 s, and the Mods screen lists the same mods (RL2 section 6);
   - **0** lines `Mixin frame metadata could not be rebuilt for ...` (ENG2). One such line means fix C hit its fail-safe in the browser: the transform went on with pre-FB5 behaviour, and the line names the class and the error. Then back out FB5 alone (restore SRC's `WebMixin.java`, sha256 `2611D77E...FBD7`); ENG2's I6 run shows FB2 is safe without it.
