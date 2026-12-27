# U1 hand-over: Webcraft beta.84 from the GitHub source, with every recipe and port carried over (base for v31)

Item it_131e5c30. Written 2026-12-25 about 10:05 PM PST. `H` is this folder, `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\U1-beta84-source`. `WU` is the work folder, `C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-U1`. `OUT` is `C:\Users\JJ\Documents\Codex\2026-12-08\con\outputs`.

## New base: paths for the other tasks

| what | path |
|---|---|
| **Stock beta.84, released** (assembled from the signed OTA manifest; every chunk sha256-checked, cache key equals the manifest's) | `OUT\U1-stock-b84-ota.html` (129,657,116 bytes, sha256 ED57F8D86A387BBA...) |
| **U1-b84-all** = stock beta.84 + every recipe and port below, auto-update off | `OUT\U1-b84-all.html` (134,663,682 bytes, sha256 0575FBFAEB1CEDF7...) |
| beta.70 control: the same recipe and port set on stock beta.70 | `OUT\U1-b70-ctl.html` |
| Recipes for beta.84 (reapply.py format, already re-anchored) | `H\recipes\*.json` (23 files, 84 recipes) |
| Ports (folder order = priority; reapply keeps the first entry per original class) | `H\ports\` (10-B5 ... 90-D, 783 entries kept) |
| GPU relocations / A2 stand-in jar | `H\gpu-relocations.json` / `H\webcraft-awt-standins.jar` (73,339 bytes, sha256 EF46A3A5972D6AFB...) |
| **Fixed reapply.py** (use this one; see "Tool bug" below) | `H\tools\reapply.py` (+ `wc.py`, `decode-wasm.cjs`) |
| Source patches against the repo at b6238a8 | `H\source-patches\ALL.patch` (combined), `A.patch`...`D.patch` + `*.json` per recipe |
| Source checkout (beta.84, b6238a8) | `C:\Users\JJ\.kiro\crew\workspace\webcraft-U1-src` |
| Built from source (hosted site, vanilla engine) | `C:\Users\JJ\.kiro\crew\workspace\webcraft-U1-src\site` |

To switch a task to beta.84, rebuild with `H\tools\reapply.py` from `OUT\U1-stock-b84-ota.html`, using `H\recipes` and `H\ports` plus your own new files. A recipe written against beta.70 must be re-anchored, and any short minified names it uses outside its anchor need `binds`. See the four cases below.

```
python H\tools\reapply.py OUT\U1-stock-b84-ota.html OUT\<tag>.html --recipes H\recipes\010-D-v29-hooks.json ... (all H\recipes\*.json in name order) --ports H\ports --gpu H\gpu-relocations.json --tag <tag>
```

`node` must be on PATH for the syntax check (portable Node 24: `WU\tools\node-v24.24.0-win-x64`). The exact command used is in `WU\logs\build-all.log` (UTF-16).

## 1. Repo and build needs (README.md, docs/BUILD_ARCHITECTURE.md, AGENTS.md)

- Repo: https://github.com/chiikabu/webcraft, commit `b6238a8` "Release 26.3.3-beta.84 (#138)", Apache-2.0. The repo holds no Mojang code or assets.
- Needs: JDK 17 (Gradle and TeaVM host), JDK 25 (game compile), Python 3.10+ (docs say 3.12) with numpy and pillow (brotli for staging), Git, Node (docs say 24), and 16 GB RAM. The link step requests a 12 GiB TeaVM heap (`--link-memory-mb 12288`) plus Gradle's 4 GiB (`gradle.properties` `-Xmx4G`). `wasm-opt` and Zig are optional; Zig is needed by `make_offline.py`. Cargo and naga are optional (WebGPU shader translator; skipped).
- Disk: the checkout plus build outputs are about 5 GB (960 GB free).
- Tools installed by U1, all inside `WU\tools` (nothing system-wide): JDK 17.0.21.1+2 (Adoptium), Node v24.24.0 (sha256 checked against SHASUMS256), Python 3.12.8 (nuget package, with numpy, pillow and brotli). JDK 25 is the one already installed at `C:\Program Files\Eclipse Adoptium\jdk-25.0.5.8-hotspot`. Zig: W3's `handover\W3-c2me-worlds\toolchain\zig-x86_64-windows-0.17.1\zig.exe`, used read-only.
- **The checkout is in the workspace, not in WU:** git fails with `.git: Invalid argument` for any repository under `C:\Users\JJ\Documents\Codex\...` (tested with `git init` there and in the workspace). So the clone is `C:\Users\JJ\.kiro\crew\workspace\webcraft-U1-src`.

## 2. JJ's 26.3 client.jar

- Found in JJ's launchers: `C:\Users\JJ\AppData\Roaming\ModrinthApp\meta\versions\26.3\26.3.jar` and Prism `libraries\com\mojang\minecraft\26.3\minecraft-26.3-client.jar`. Both have sha1 `e877b6a07acd633fb3bb475002175cec036e7b87` = the 26.3 version json's `downloads.client.sha1` = the sha1 in the repo's `patches/manifest.json`. Nothing was downloaded from Mojang. No sign-in or account was used.
- `build.py` expects a launcher folder with `versions/26.3/26.3.jar` and every library in its manifest. Modrinth's folder lacked one (`lwjgl-freetype-3.4.3.jar`), so `H\tools\make-mcdir.py` builds `WU\mcdir`. It copies the jar and json and every library from ModrinthApp or Prism when the sha1 matches the version json; any library missing from both would be downloaded from the json's Mojang URL and sha1-checked, but none was needed. `assets` is a junction to ModrinthApp's assets (index 34 present).

## 3. Build from source and check against the release

Commands (from `WU`; `H\tools\build-src.py` sets JDK17_HOME, JDK25_HOME, JAVA_HOME and PATH, and passes `--minecraft-dir WU\mcdir`):

```
python ulock.py src-pre 10 cmd /c "python build-src.py sources --source-workers 1 --fast && python build-src.py jar --fast && python build-src.py compiler --fast"
python ulock.py link8192 12 python build-src.py link --fast --link-memory-mb 8192
python ulock.py stage 10 python stage-src.py          (build.py site --fast; then make_offline.py, see open item 2)
```

| step | result | time | memory |
|---|---|---|---|
| sources + jar + compiler | BUILD SUCCESSFUL (Vineflower sources, patched client jar, TeaVM fork published to `build/teavm/maven`) | 5 min 35 s | Gradle 4 GiB, sources 1 worker |
| link (conductor's 9:15 ruling: 8192 MB at >=12 GB free) | BUILD SUCCESSFUL in 4 min 32 s, `classes263.wasm` split ("nothing over 7000000"), engine in `build/engine` | 9:34-9:39 PM | **measured peak about 15.5 GB in use** (free 16.2 GB -> low 0.7 GB on one 30-s check; the stop rule needs two, so no stop) |
| site (`build.py site --fast`) | staged `webcraft-U1-src\site`, rc 0 (no WebGPU shaders: naga and cargo missing; WebGL2 is the default) | ~4 min | 4.7 GB |
| offline HTML (`make_offline.py --formats html`) | **fails**: `ValueError: WSC05 Python roundtrip mismatch` (scripts/wsc05.py line 679), on Python 3.15 and on 3.12.8 | - | - |

Check against the release:
- The released beta.84 is not a GitHub release asset. I built it the way the in-place updater does, from `https://chiikabu.moe/dl/ota/manifest.json` (version `26.3.3-beta.84`, cache key `27c1e33b98ff..._d2487e7b893bbe98_sound`) plus D's stock beta.70 HTML. All 15 chunks were downloaded and sha256-checked; 9 changed against beta.70 (`H\tools\fetch84.py`, D's `build_stock70.py`).
- Version string: from-source `site/index.html` and `U1-stock-b84-ota.html` both carry `webcraft-version` = `26.3.3-beta.84`.
- Boot with 0 mods, headless Chrome (`H\tools\site-test.ps1`): the from-source site (served by `scripts/serve_minecraft_web.py`) reaches `TitleScreen` with 0 console errors (`WU\logs\shots\U1-src-site-title.png`: buttons drawn, "webcraft-26.3.3-beta.84"). The released HTML also reaches `TitleScreen` (`U1-stock-ota-title.png`).
- Not compared byte for byte: the from-source site is a hosted build without the linked mod engine (`scripts/mod_engine/prepare.py`, not run), while the release is an offline single-file HTML with the mod engine. v31 is built on the released HTML, as the conductor ruled at 9:15.

## 4. beta.70 -> beta.84 and every recipe and port

`git log 11bf377..b6238a8` has 35 commits (14 releases, 21 changes; 61 files, +6473/-417). The commits that touch what our recipes patch:

| commit | what | effect on our set |
|---|---|---|
| 6e790a5 (#104, beta.71) | Publish embedded assets before WASM load | **fixes D's `boot-defer-teavm-load`** (TeaVM.wasmGC.load now runs after the asset globals are set); dropped. `boot-asset-snapshot` is still needed (`WebPackResources` still clears `__minecraftAssetsBinRaw` after the first read), re-anchored |
| dccf8bb (#128) | StrictJsonParser, pure plugin mixin caching | adds a 4th mixin-config loop, so A2 070's anchor matched 4 times; re-anchored |
| fc6c2ea (#123), 40fd8e1 (#113) | BreakIterator, enum mixin field inits, tableswitch remap | the ctor copy now ends `return Tl(...),c.push(u?176:177)`; C2's `c2-ctor-wrapop-4` re-anchored. Upstream's BreakIterator is in the translator; A2's BreakIterator in the stand-in jar is unaffected (UAX #14/#29 checked, upstream's is simpler) |
| a10acf6 (#137) | renderer/model compat shadowing, HttpURLConnection superclass | no recipe or port touches the same code (no shared strings; counts unchanged on the control) |
| others (cursor, touch, Escape, WebGPU, DH LOD, chunk pacing #135) | engine and page | no anchor hit |

The minifier renamed many short names between beta.70 and beta.84 (for example `Ie->Qe`, `Qa->nn`, `Pu->tc`, `mc->Mc`, `Ka->en`). reapply.py renames those found in an anchor. **Names used only in a replacement are not renamed unless a recipe lists them in `binds`.** I checked every replacement two ways (`H\tools\freeids2.py`: function bodies; `H\tools\fpids.py`: usage fingerprints) and by hand. Four recipes called stale names and now have binds:

| recipe | stale name in beta.84 | fix |
|---|---|---|
| A2 `A2-plugin-mixins-targeting`, X4 `x4-plugin-mixins-polynametag` | `Qa`, `Ie`, `Pu` are other functions in beta.84 | binds (resolve to `nn`, `Qe`, `tc`) |
| X2 `x2-member-ports`, X3 `x3-member-ports` | `Ka` (ACC_PUBLIC = 1 in beta.70) is now an `Object.freeze([...])` array | bind `Ka` via `accessFlags:Ka|yo,code:null` (-> `en`) |
| X2 `x2-static-field-ports`, X3 `x3-static-field-ports` | `mc` (`Object.prototype.hasOwnProperty`) is now the string `"java/time/"` | bind `mc` via `var e=b(e),a=mc.call(c,e)?c[e]:null;` (-> `Mc`). Without it every mod failed with `mc.call is not a function` (run U1-all-a1) |

**Tool bug in D's reapply.py (fixed in `H\tools\reapply.py`, affects beta.70 builds too):** its lexer read `/* ... */` as a regex literal. In a replacement that starts with a comment (X2, X3), every short name after it was skipped by the rename, even with binds. The fixed lexer reads comments as their own token. Every other task that uses binds or fuzzy renames in commented replacements should switch to this copy.

Full table, one row per recipe (89 rows: applies as is / re-anchored / binds added / fixed upstream / not in build, and the source file of its source patch): **`H\recipe-table.md`**. Summary:

| result on beta.84 | recipes |
|---|---|
| applies unchanged | 76 |
| re-anchored | 3 (`boot-asset-snapshot`, `c2-ctor-wrapop-4`, `A2-plugin-mixins-targeting`) |
| binds added (stale names) | 5 (`x4-plugin-mixins-polynametag`, `x2/x3-member-ports`, `x2/x3-static-field-ports`) |
| fixed upstream, dropped | 1 (`boot-defer-teavm-load`, 6e790a5 #104) |
| not in the build | 4 (C3's `047-c3-zip-engine` replacement of B4's 047: C3's hand-over says work in progress; B4's 047 is used) |

Result: `reapply.py` on beta.84 applies all 84 recipes (`ok`, none failed), node --check ok on 9 scripts.

Ports: `H\port-table.md`. 927 entries from 11 sources -> 783 kept. Order (first entry per original class wins): B5, B4, X4, X3, X2, C2, W3, A2, B2 (E's extra), W1 (E's extra), D. Ports are class-byte replacements for mod classes, matched by the original bytes, so they do not depend on the beta. 48 originals have two different ports; the earlier folder wins. Most of those are newer hand-overs replacing D's v29 "left out" entries (C2's 37 Polydium ports, B4's ModernFix measure_time and Async Logger ports, X3's RenderPearl ports). B2's 80 and W1's 19 entries are all shadowed by later copies of the same entries in B4 and W3.

Source patches (step 4's "write each still-needed recipe also as a source patch"):
- All 84 recipes in the build are written as source changes (`H\source-patches\A.json`...`D.json`: 38 + 24 + 10 + 12 rows, all `source-patch`, none `not-clean`).
- Files: `minecraft-web-jvm-translator.js`, `minecraft-web-jvm-bridge.js`, `minecraft-web-shell.js` (B5's boot:4), `minecraft-web-openal.js`, `minecraft-web-modrinth.js`, `minecraft-web-updater.js`, `scripts/make_offline.py` (boot_main and the inline OTA script), and `gradle/web263/wasm-runtime-patch.gradle.kts` (TeaVM's runtime.js has no source in the repo, so D's runtime recipes and E's 032 are text patches in the Gradle step that copies it; they fail the build if the text is not found).
- `ALL.patch` combines them. There were 6 conflicts, all in the translator, each resolved by keeping both sides (`ALL-merge-notes.md`). `git apply --check` passes on b6238a8. node --check passes on every changed .js and py_compile on make_offline.py. No `</script`, `<!--`, `]]>` or `.innerHTML` was added.
- **Not built or run yet.** The link above is stock source. A build with `ALL.patch` applied, and its 140-jar run, are open (item 3).

## 5. U1-b84-all with all 140 jars

Run `H\tools\u1-test.ps1 OUT\U1-b84-all.html U1-all-a2`: 140 jars + A2's stand-in jar, headless Chrome, one slot, waits up to 600 s for the mod-errors screen, then Done, then title.

| build | records: full / partial / refused | screen | buttons |
|---|---|---|---|
| B5-a3 (beta.70, B5's set; B5 hand-over) | 129 / 8 / 4 | WebModErrorsScreen | drawn |
| **U1-all-a2 (beta.84, all hand-overs)** | **133 / 5 / 4** (142 records) | GenericMessageScreen -> `Screen`, never WebModErrorsScreen | **none** (`kiro-gui-check` NOGUI 0.00, `WU\logs\shots\U1-all-a2-errors.png`: 3D backdrop only) |
| U1-ctl70-a1 (beta.70, the identical set) | 133 / 5 / 4 (142 records) | the same `Screen` | none (`U1-ctl70-a1-errors.png`: the same backdrop) |
| U1-all-a1 (beta.84, before the Ka/mc binds) | 0 records | mod errors, every mod "mc.call is not a function" | drawn |

- Partial: nbtac (RealmsMainScreen mixin; Webcraft has no Realms screen), modernfix, polycompose, polydium, polyplus. Refused: iris, sodium, sodium-extra, sspb (by design).
- Better than B5: 4 mods move from partial to full. The new ports from A2, C2, X3, X4 and W3, which B5's set did not have, cause that move; beta.84 does not (the beta.70 control gets the same counts).
- **Worse than B5: the menus are not reached; only a bare 3D backdrop draws.** The beta.70 control with the same set shows the same thing, so this is not a beta.84 regression. Per the conductor's 9:15 ruling, it is the Polydium black-card problem the Polydium task is bisecting (suspect `opengl/MixinGlBufferNoUnmapFlush`). Noted, not fixed in U1. B5's set had no C2 Polydium ports and no A2 lobby ports, which is why B5 reached the mod-errors screen.
- Peak memory of the 140-jar run: about 6.9 GB (beta.84) and 11.0 GB (beta.70 control).

## Still open

1. The menus with 140 jars: the Polydium black-card problem (Polydium task). Rerun `u1-test.ps1` on a rebuilt U1-b84-all when its fix lands.
2. `make_offline.py` fails with `WSC05 Python roundtrip mismatch` on the from-source site (Python 3.15 and 3.12.8, Zig 0.17.1). Likely cause, not proven: the `--fast` link skips wasm-opt, and the WSC05 packer may not round-trip the unoptimized module. Next try: install Binaryen `wasm-opt` in `WU\tools` and run the link without `--fast`, or run `make_offline.py --no-cache` with Zig 0.16 as the docs name. The hosted site works and boots, so the source build itself is proven.
3. Build with `ALL.patch` applied (sources/jar/link/site, plus `scripts/mod_engine/prepare.py` for the mod engine), then the 140-jar run, to show the source patches give the same result as the recipes.
4. C3's 047 zip-engine replacement: add `recipes-handover-snapshot\047c-C3-zip-engine.json` (it needs no change for beta.84; checked in the dry run) once C3 hands it over, in place of `047-B4-zip-engine.json`.
5. Hand-overs are a snapshot of 8:45 PM PST (`H\recipes-sources.tsv`, `H\ports-sources.tsv`). A2's work-folder recipes and ports and E's work-folder recipes were taken as they were then.

Not checked: byte comparison of the from-source HTML with the release (different kind of build); the mod engine from source; worlds and multiplayer on beta.84 (v31's own items). Lock use: every build and test step took a free slot through `H\tools\ulock.py` (>= 7 GB free for tests, >= 10 GB for builds, 12 GB for the link, lines ending ` pid=<N>`, logged in `locks\lock-events.log`). No lock of mine is left.
