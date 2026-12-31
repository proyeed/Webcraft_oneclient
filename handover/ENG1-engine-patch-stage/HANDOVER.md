# ENG1: every accepted Webcraft engine patch staged in one tree, ready for the engine build (item it_2c6c4372)

Written 2026-12-28, 12:25 PM to 12:45 PM PST. `E` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\ENG1-engine-patch-stage`, `H` = `...\webcraft-goal\handover`, `SRC` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-b93src`.

Offline only, because JJ is online. No browser, CDP, test Chrome, InitTest or engine build was run.
- `SRC` and the other hand-over folders were only read. Nothing went to the Desktop.
- No part of any patch was dropped, switched off or simplified. Every staged file is byte-identical to its hand-over's file (sha256 checked).
- Peak memory was one javac/java process under 3 GB, plus one 26-second Python splice dry run.

**Short version.**
- **Staged tree:** `E\src` is a git worktree of `ace3e3b` with 190 + FB2 + FB3 + FB5 + S34 on top: 9 files.
- **Combined patch:** `E\patches\ENG1-engine.patch`, sha256 `56FC76CE...A528`. SRC3's build script accepts it (`holds ENG1-engine.patch`).
- **Two problems found and fixed while staging:**
  - Without fix (a), the build would have stopped. FB2 and FB3 replace port263 edit files but did not update `patches\manifest.json`, and the `sources` step checks every generated source against that file's sha256.
  - Without fix (b), FB5 would not have reached the page. SRC3's splice does not take `p-engine-mixins`, the chunk that holds WebMixin.
- **Checks:**
  - javac output of the 4 port classes is byte-identical to FB2's own javac classes (3 classes) or instruction-identical to FB3's harness class (EntityRenderDispatcher).
  - ENG1's compile of the original mixin runner reproduces the b93 `mixin-classes.zip` 12/12.
  - The harness gives `restored=null` on all 9 class/side runs.
  - S34's dumps are byte-equal, and S34's repo test gives 4 OK.
- Build commands, memory needs and fold-in steps: `E\BUILD.md`.

## 1. Inventory

Every HANDOVER.md modified on 2026-12-28 (36 folders) was searched for engine-side changes: port263 edits, `target_teavm_263` Java, `scripts\mod_engine` Java and engine chunks.

| # | source hand-over | what (the brief's name) | files in `E\src` | order rule |
|---|---|---|---|---|
| 0 | `H\S8-b93-one-reload\190-S8-fold-mod-packs-into-first-load.beta93.patch` (sha256 `E7747C1C...B704`), already in `SRC` and in b93-23 and later | the first-load fold, patch 190 | `target_teavm_263\...\client\web\WebMain.java`, `...\web\mods\WebMods.java` | base. Staged result equals `SRC`'s files (sha256 `3F934E33...` and `26EF0DD0...`) |
| 1 | `H\FB2-server-fallback-ports` section 6 step 3 | damage/explosion/chunk hook fix, Webcraft part: LivingEntity `originalDamage`, ServerLevel loop shape, ChunkMap unload order | `patches\port263\net\minecraft\world\entity\LivingEntity.json`, `...\server\level\ServerLevel.json`, `...\server\level\ChunkMap.json`, plus 3 hashes in `patches\manifest.json` | must ship with or before FB5 (#3) |
| 2 | `H\FB3-render-fallback-ports` section 1 (`F\engine\EntityRenderDispatcher.port263.json`) | entity/boat renderer fix: keep modernfix's `EntityRendererMap` and copy only an `ImmutableMap`, so mod boats are still added | `patches\port263\net\minecraft\client\renderer\entity\EntityRenderDispatcher.json`, plus 1 hash in `patches\manifest.json` | page ports `FB3\ports-erd` only on a stock built from this tree |
| 3 | `H\FB5-chop-frame-locals` section 4 | fix C: rebuild frame metadata before a Mojang-body retry | `scripts\mod_engine\mixin\WebMixin.java` (into `mixin-classes.zip` / `p-engine-mixins`) | only with FB2 ServerLevel (#1). Both are in this tree |
| 4 | `H\S34-modjar-inflate` section 6 | nested-jar unzip fix in the mod jar scan (no second inflate pass) | `target_teavm_263\...\web\mods\ModJarInspector.java` | none |

The "terrain" part of the damage/explosion/chunk/terrain item is FB2's NoiseBasedChunkGenerator change. It is **mod-side only** (zfastnoise annotation, FB2 `ports`) and has no engine part. Its harness result is checked here anyway (section 3.3).

Checked and **not engine patches** (page recipes or port entries only, nothing to stage):
- PX1: CIOEngine WebSocket is the port entry `PX1-CIOEngine-websocket.json` plus recipes 720/721, so it is page-side.
- HOOK1, HOOK2 (recipe 710), FB1 (diagnosis only), FB4 (port + recipe 625), INJ1, INJ2, NET2, S29-S33, S35, CMP1.
- S19, S20 and S25 are recipes, which rely on the engine's existing `FileExports.clean()` rule.

**Ideas that are not written patches** (nothing to stage; named so nobody looks for them):
- S24/S25's suggested `x_fsReadRange` engine export;
- S32's "Inflater cut needs an engine change", which is S34's patch, #4;
- S34 section 5's possible WebMods inspect-result reuse;
- S11/S14's async weave slices.

## 2. Merge notes

- **No two patches touch the same source file.** The only shared file is `patches\manifest.json` (FB2 and FB3), and it was merged by hand as follows.
- **(a) Manifest hashes, added by ENG1.** `scripts\buildlib\sources.py apply_patches` runs `apply_edits(raw, edits)` and stops with `patch for X did not produce the expected source` unless the result has the manifest's `sha256`. Neither FB2 nor FB3 changed the manifest. `E\tools\stage.py` changed exactly those 4 hash strings (diff `E\logs\manifest.diff`):

| output | old sha256 | new sha256 (= hand-over `.java`) |
|---|---|---|
| `port263/java/net/minecraft/world/entity/LivingEntity.java` | `a9bfbddca9bc...` | `5c4c646a86ca...` (FB2 `LivingEntity.java` `5C4C646A...22BF`) |
| `.../server/level/ServerLevel.java` | `405c644ddf0a...` | `adda238ee0f4...` (FB2 `ADDA238E...39A0`) |
| `.../server/level/ChunkMap.java` | `65f64b159c81...` | `e19dedbc3da2...` (FB2 `E19DEDBC...24B5`) |
| `.../client/renderer/entity/EntityRenderDispatcher.java` | `aeab2b51906a...` | `746b38993716...` (FB3 `746B3899...F6A0E8`) |

  The `raw` hashes do not change, because `build\raw` is the same decompile. No other manifest entry uses these edit files (each is used once).
- **(b) Splice, `E\tools\splice_hybrid_eng1.py`.** This is SRC3's splice plus `p-engine-mixins` (see BUILD.md). Its dry run on SRC3's inputs reproduces `stock-b93-190-hybrid.html` byte for byte.
- **S34** was applied with `git apply` of its own patch. The result equals `S34\src\new\ModJarInspector.java` (`7E8C2952...4709`).
- **FB5** is a whole-file replacement. The base matched (`2611D77E...FBD7`).
- **Patch 190** was applied first, with `git apply`.
- Line endings: the repo has `* -text`, and files were copied as bytes.

Staged file hashes (`E\logs\stage.txt`) and the diffstat (`E\logs\diffstat.txt`):
```
 patches/manifest.json                              |   8 +-
 .../renderer/entity/EntityRenderDispatcher.json    | 296 ++++++++++-----------
 .../net/minecraft/server/level/ChunkMap.json       |   2 +-
 .../net/minecraft/server/level/ServerLevel.json    |   2 +-
 .../net/minecraft/world/entity/LivingEntity.json   |   2 +-
 scripts/mod_engine/mixin/WebMixin.java             |  39 +++
 .../java/net/minecraft/client/web/WebMain.java     |   3 +
 .../minecraft/client/web/mods/ModJarInspector.java |  98 ++++++-
 .../net/minecraft/client/web/mods/WebMods.java     | 102 +++++++
 9 files changed, 379 insertions(+), 173 deletions(-)
```

## 3. Checks, raw output (`E\logs`)

### 3.1 Staging (`stage.txt`)
```
FB2 port263/net/minecraft/world/entity/LivingEntity.json   raw ok | old edit -> manifest a9bfbddca9bc ok | new edit -> 5C4C646A86CA == LivingEntity.java | manifest a9bfbddca9bc -> 5c4c646a86ca
FB2 port263/net/minecraft/server/level/ServerLevel.json    raw ok | old edit -> manifest 405c644ddf0a ok | new edit -> ADDA238EE0F4 == ServerLevel.java | manifest 405c644ddf0a -> adda238ee0f4
FB2 port263/net/minecraft/server/level/ChunkMap.json       raw ok | old edit -> manifest 65f64b159c81 ok | new edit -> E19DEDBC3DA2 == ChunkMap.java | manifest 65f64b159c81 -> e19dedbc3da2
FB3 port263/net/minecraft/client/renderer/entity/EntityRenderDispatcher.json raw ok | old edit -> manifest aeab2b51906a ok | new edit -> 746B38993716 == EntityRenderDispatcher.java | manifest aeab2b51906a -> 746b38993716
FB5 scripts/mod_engine/mixin/WebMixin.java base 2611D77E594B.. -> 3925BE98B664..
S34 git apply rc 0 Checking patch .../ModJarInspector.java... | Applied patch .../ModJarInspector.java cleanly.
S34 target_teavm_263/.../ModJarInspector.java == S34\src\new\ModJarInspector.java (7E8C29522FD7..)
manifest end-to-end: 4 changed outputs reproduce their manifest sha256
```
- `raw ok` means `SRC\build\raw\<class>.java` matches the manifest's raw sha256.
- `old edit -> manifest ok` means the unpatched edit file still gives the old hash. That proves the replay is the build's own.
- Build-script checkout check (`checkout-check.txt`): `worktree ...\ENG1-engine-patch-stage\src holds ENG1-engine.patch`, and `git apply --check --reverse` returns rc 0.

### 3.2 javac per changed file (`javac-port263.txt`, `cmp-classes.txt`, `runner-vs-mixin-classes.txt`)
- **Port classes.** `E\tools\gen.py` writes the 4 sources that the `sources` step will write. They were compiled with javac 25 (`-g:vars -proc:none -implicit:none`), using FB2's classpath file `FB2\work\jc\cp.txt` (unpacked engine port + official classes + 222 Prism jars) and FB2's `org.jetbrains.annotations.Contract` stub. Result: rc 0, 15 classes.
```
net\minecraft\server\level\ChunkMap.class        ENG1 3BD43D3D99C2  FB2-javac 3BD43D3D99C2  same=True
net\minecraft\server\level\ServerLevel.class     ENG1 39812E580D4C  FB2-javac 39812E580D4C  same=True
net\minecraft\world\entity\LivingEntity.class    ENG1 39167D61B28B  FB2-javac 39167D61B28B  same=True
(all 14 FB2 classes incl. inner classes: same=True)
ERD web263LoadRenderers: 69 vs 68 lines, identical=False   (only diff: javac's extra scope label after ASTORE 3; same instructions)
ERD web263GetOrRefreshRenderer: 52 vs 51 lines, identical=False   (same: one label)
ERD onResourceManagerReload: 26 vs 26 lines, identical=True
```
  FB2's harness classes `*-port-javac.class` were made from those same javac bytes (FB2 section 3), so FB2's proof classes are what this tree compiles to.
- **Mixin runner** (FB5). The 6 sources in `scripts\mod_engine\mixin` were compiled the way `prepare.py` does it: `--release 21 -proc:none`, with `menv\mixinlibs` on the classpath and JDK 25.
```
mixin-classes.zip sha256 e98175c412d97517 web/mixin entries 12
orig identical 12 of 12 differ: []
stage identical 10 of 12 differ: ['WebMixin$Errors.class', 'WebMixin.class']
```
  So this compile reproduces the build's own classes, and the staged tree changes only WebMixin.
- **ModJarInspector** (S34): javac rc 0 together with S34's `Run.java` and its `WebModDynamicRegistry` stand-in.

### 3.3 Harness reruns (`run-eng1-*.txt`; FB5's runner copied as `E\tools\run5-eng1.py`, writing to `E\work\h5`)
- **FB2 + FB5 together.** Settings: `FB5_CPFIRST` = ENG1's compiled staged runner; `FB5_ENGINE` = FB2's 3 port classes; `FB5_MODS` = FB2's 3 mod entries. Result, 11 s:
```
eng1-fb2 net.minecraft.world.entity.LivingEntity client exit 0 [result] transformed=true failures=0 restored=null
eng1-fb2 net.minecraft.world.entity.LivingEntity server exit 0 [result] transformed=true failures=0 restored=null
eng1-fb2 net.minecraft.server.level.ServerLevel client exit 0 [result] transformed=true failures=0 restored=null
eng1-fb2 net.minecraft.server.level.ServerLevel server exit 0 [result] transformed=true failures=0 restored=null
eng1-fb2 net.minecraft.server.level.ChunkMap client exit 0 [result] transformed=true failures=0 restored=null
eng1-fb2 net.minecraft.server.level.ChunkMap server exit 0 [result] transformed=true failures=0 restored=null
eng1-fb2 net.minecraft.world.level.levelgen.NoiseBasedChunkGenerator client exit 0 [result] transformed=true failures=0 restored=null
eng1-fb2 net.minecraft.world.level.levelgen.NoiseBasedChunkGenerator server exit 0 [result] transformed=true failures=0 restored=null
```
- **Control: the staged runner is really in effect, and the order rule holds.** ServerLevel with no FB2 overlay:
```
eng1-c-alone (staged WebMixin) ServerLevel client/server  [result] transformed=true failures=1 restored=[]        <- C without FB2: the wrong order FB5 warns about
eng1-orig    (original WebMixin) ServerLevel client/server [result] transformed=true failures=0 restored=[explode(...)]   <- b93-32 state
```
- **FB3 EntityRenderDispatcher.** ENG1's javac class, plus FB3's 2 `ports-erd` classes, plus the staged runner:
```
eng1-erd      ... EntityRenderDispatcher client exit 0 [result] transformed=true failures=0 restored=null
eng1-erd-base ... EntityRenderDispatcher client exit 0 [result] transformed=true failures=0 restored=[onResourceManagerReload(...)V]
```
  The woven class (javap) calls `handler$zza000$fabric-rendering-v1$createArmorRenderers` and `redirect$zzd000$modernfix$setRendererField`. Port code is still present: 4 `ImmutableMap` refs and 5 `webDynamicEntityRenderersHook` refs.
- **S34.** The staged `ModJarInspector` with S34's `Run dump`:
```
synth stage FC4541AE1BB7E6E9...CB993F  S34-old FC4541AE1BB7E6E9...CB993F  same=True
real  stage 97AED39B513459C8...A66909  S34-old 97AED39B513459C8...A66909  same=True
```
  The repo test, `python scripts\test_mod_jar_inspector.py` in `E\src`, gives `Ran 4 tests in 1.633s OK`.
- **Splice tool dry run** (`splice-dryrun.txt`):
```
p-engine-mixins 1714328 sha256 3e6024aec72dbc1c | site mixin-classes.wcp.gz 1714328 sha256 3e6024aec72dbc1c | equal True
wrote ...\work\splice-dryrun.html 129222069 sha256 5EEE78C6A9C50089C6D64A49365DA0A6DC4C6FE70C488D794FCB46EF4CB564E4
SRC3 hybrid sha256 5EEE78C6A9C50089C6D64A49365DA0A6DC4C6FE70C488D794FCB46EF4CB564E4
```
  The 129 MB dry-run page was deleted afterwards.

## 4. Files

| path | what |
|---|---|
| `E\src` | staged worktree (detached `ace3e3b`, uncommitted changes, so the build script's HEAD check passes) |
| `E\patches\ENG1-engine.patch` | combined patch, 58,603 B, `56FC76CEE5243F6F1FE46D6CB92A9EA3C93D9FFD527AF7C3DB616A3B24C1A528` |
| `E\BUILD.md` | build commands, memory, post-build checks, splice, fold-in |
| `E\tools\stage.py` | copies and checks the hand-over files, updates the manifest hashes |
| `E\tools\gen.py` | writes the 4 generated port sources to `E\work\gen` |
| `E\tools\build93-src-eng1.py` | SRC3's build script with the defaults set to ENG1 |
| `E\tools\splice_hybrid_eng1.py` | SRC3's splice plus `p-engine-mixins` |
| `E\tools\run5-eng1.py` | FB5's harness runner with its output moved into `E` |
| `E\work\jc\out`, `E\work\runner-stage`, `E\work\runner-orig`, `E\work\s34` | compiled check classes |
| `E\logs\*` | the raw outputs quoted above |

## 5. Not staged, not checked, risks

- **Not staged:** nothing that the hand-overs ship as an engine patch was left out. The page-side parts (FB2/FB3/FB4/PX1 ports, recipes 625/700/710/720/721 and so on) go into the recipe build on top of the new stock, as BUILD.md says.
- **Not run:** the full engine build, TeaVM, the wasm link and any browser check. They are JJ-offline work.
- FB3's handler count (15/15) was not recomputed; only the result line and the two retargeted handlers were checked.
- The `sources` step was not run, because a fresh worktree has no `build\raw`. Its exact check was replayed with the repo's own `source_edits.apply_edits` on `SRC\build\raw`, whose hashes match the manifest.
- **Risk:** the new engine wasm moves global indices, so RLD1/SRC3 396/397's byte signature in `boot:6` may need a new value, as happened for b93-23. BUILD.md check 4 catches this before a preview is built.
- **Risk:** FB5's reflection on a final field in the browser JVM translator is unproven offline (FB5 section 9).
- **Risk:** ChunkMap's earlier budget check may let a slow save finish instead of deferring (FB2 section 8).
