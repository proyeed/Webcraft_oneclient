# SRC3: beta.93 source build with S8 patch 190, splice, b93-22 (item it_bd4d694e)

Written 2026-12-27 and updated at 6:10 PM PST. `D` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\SRC3-b93-source-190`, `SRC` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-b93src` (worktree of ace3e3b + patch 190).

## 0. Summary (after the conductor's 5:52 PM ruling)

- **b93-22 (Desktop): built on the release stock, without patch 190** (section 9):
  - `C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b93-22.html`
  - `...-b93-22-lithium.html`
  - `v31-preview-b93-22-WHAT-TO-TEST.txt`
- **b93-23 (in `D\build` only): the hybrid with patch 190** (section 10). It is the release page plus the source-built engines. One browser start (src3a) reached the PolyPlus lobby cold in 131 s, with **one** `Reloading ResourceManager` and the S8 line `[webmods] A11/S8: 4 extracted resource pack(s) in the first resource load (4 added to options.txt)`.
- The original same-JS splice of the source page is impossible (sections 1-4), as found before. That part of the record is unchanged below.

## 1. First result: stopped at the splice check, as the brief requires

The source build itself works: every step ended `RC 0` and wrote `D\build\src-b93-190-offline-sound.html` (122,398,304 bytes, sha256 `28e66e5159bceaae...`). But `splice_engine.py --report` finds the three recipe-target chunks **p-boot, p-jvm and p-ppmd different** from the release (stock-b93-ota.html). I did not force that splice. `stock-b93-190.html` (the full splice) was never written. The hybrid in section 10 replaces it.

The diff (section 4) shows the cause: the toolchain in ace3e3b does not reproduce the release's packaging. The difference is not caused by patch 190, which touches only `WebMain.java` and `WebMods.java`.

## 2. Newest beta (checked 4:14 PM PST)

- `git ls-remote --tags`: the repo has **no tags**. The releases API returned an empty list.
- `origin/main` = `fc1a317` (2026-12-27 2:17 PM PST, "Add Bedrock-style mobile touch controls ... (#175)"). It is 7 commits after ace3e3b (#168 to #175), and none of them is a release. `webcraft-version.json` on main still says `26.3.3-beta.93`.
- **No beta newer than 26.3.3-beta.93.**

## 3. Steps, times and peak memory (`D\logs\src-all.log`, `D\logs\src-package.log`)

| step | ran | wait for free slot / test browser | peak use (ulock) |
|---|---|---|---|
| checkout (worktree + `git apply` 190) | 16:14:33-16:14:34 | none | small |
| pre: sources | 16:14:34-16:16:04 | none | 0.9 GB |
| pre: jar | 16:16:04-16:16:34 | none | 2.6 GB |
| pre: compiler | 16:16:34-16:21:04 | none | 5.0 GB |
| link (8192 MB + wasm-opt -O3) | 16:52:16-16:58:16 | 16:21-16:52 waited for the test browser | 13.8 GB (free 18.2 -> 4.4) |
| modlink | 17:04:19-17:08:19 | 6 min | 13.3 GB (free 17.5 -> 4.1) |
| prepare | 17:08:19-17:11:49 | none | 4.3 GB |
| site --fast + make_offline | 17:22:53-17:30:23 | 11 min | 11.8 GB (free 16.8 -> 5.0) |
| out | 17:30:24 | | |
| package (rerun, release path) | 17:35-17:43:52 | waited for test locks (browser2.lock, 9-17 test chrome processes) | ~0 (all cache hits) |

Total: 75.8 min for the first run, plus 8.6 min for the package rerun. Free memory never stayed under 1.5 GB. Every lock was released (lock-events.log, `U1 released ... rc=0`).

## 4. Splice report and diff

`D\logs\splice-report2.txt`, run with the win1252 decoder fix (section 5):

```
p-boot                   DIFFERS  stock      50999  source      58354
p-engine                 DIFFERS  stock        123  source        123
p-engine-classes         DIFFERS  stock   17029322  source   17190827
p-engine-fabric          same
p-engine-intermediary    same
p-engine-mixins          same
p-engine-table           DIFFERS  stock    1318926  source    1319117
p-engine-wasm            DIFFERS  stock   16717720  source   16322447
p-jvm                    DIFFERS  stock    1848942  source    1848316
p-lang                   DIFFERS  stock    1213700  source    1214120
p-limg                   DIFFERS  stock    6035511  source    3054399
p-ppmd                   DIFFERS  stock     438203  source     433861
p-rest                   DIFFERS  stock    1650716  source    1366844
p-sfx                    same     stock   55239138  source   55239138
p-wasm                   DIFFERS  stock    9139530  source    4678528
stop: recipe-target or missing chunks differ: ['p-boot', 'p-jvm', 'p-ppmd']
```

Content diff (`D\tools\diff3.py`, `D\tools\diff4.py`; output `D\logs\diff3.txt`; files in `D\diff\`):
- **p-jvm**: `js_bridge` is byte-equal. `js_translator` is 3,789,262 bytes in the release and 3,788,558 here.
- **p-boot**: slots 1 and 3-6 are equal.
  - Slot 0 (the PPMd decoder wasm) differs: the function order and type indices differ, which points to a different C compiler or Zig build.
  - Slot 2 is 34,294 bytes in the release and 52,562 here. Ours adds `__minecraftHTML85Decode`, and minified variable names differ (`t` vs `r`). That means a different esbuild version, or the newer HTML encoder.
- **js_all** (in p-ppmd): `js_asset_pack` differs in minified names and in a real signature (`unpackUhex03:function(e,t,r)` in the release vs `(e,t,r,n)` here). `js_net`: the release **bakes the obfuscated built-in relay list** (`var x=["WjsH0fg+..."]`). Our build has none (`var T=[]`). That list comes from a private relays file we do not have.
- **p-wasm**: the release holds archive member `wasm` (raw 31.5 MB, MCDC001 deflate). Ours holds `wsc05` (8.6 MB, MCXC001 xz). The release's boot JS reads the first format, so our main engine cannot simply be dropped into the release page.
- **p-rest**: the release has `wgsl_wasm` and `wasm_b64_js_simd_kernels_0`. Ours has no `wgsl_wasm`, has `wsc5_b64_js_simd_kernels_0`, and adds `uhex_wasm`.
- **WebGPU is missing from our build:** the logs say `wgsl-translator: cargo not found` and `no WebGPU shaders (naga not found)`. This PC has no Rust/cargo and no naga.
- Mod engine chunks (p-engine-*) use the same gzip format in both. Their content differs, as expected from WebMods.java.

**Reading:** the release page was packed by a newer or differently configured packer than the scripts at ace3e3b (`wsc05` vs raw wasm, HTML85 boot code, relays baked in, naga and cargo present). So the JS chunks cannot match, and a same-JS splice is not possible from this tree.

## 5. Fixes I made to the scripts (copies in `D\tools`; the S9 originals are untouched)

- `build93-src.py`:
  - `--out` now defaults to `D\build`.
  - `pre` takes its slot at 8 GB, per the brief.
  - `link`, `modlink` and `site`/`package` take their slot at 12 GB and first wait until no `browser*.lock` is held and no chrome.exe with a webcraft `--user-data-dir` runs (`test_browser_running()`).
  - New step `package` (`build.py package --mod-engine build/mod-engine`, ZIG on PATH) replaces `site` in the default list, because the release path is `package` (Brotli 11, `--profile extreme --xz-preset 9 --no-relays`). Its output was byte-identical to `site --fast`, because make_offline's cache hit.
- `splice_engine.py`: a decoder for `data-enc="win1252"`. ace3e3b's make_offline writes Win1252-HTML payloads, and B90's `wc.py` only knows uutf4/b64. Without it, every chunk compared as different (first report: `D\logs\splice-report.txt`). With it, p-sfx compares `same`, which confirms the decoder.
- `build22.py` and `build93_11s.py`: CR1's build21.py and B93-11's build93_11.py with the output renamed to b93-22 and the stock read from env `SRC3_STOCK` (`D\build\stock-b93-190.html`). The recipe line is CR1's, then `OPT2-options-still-empty`, `RLD1-false-webgpu-reload` and `FRZ1-msdf-glyph-sdf`, per the conductor's 5:34 PM and later messages. PP3 is left out. Checked (`D\tools\ids22.py`): with the b93-21 dirs only, the ids are 230/230 in the same order as `CR1\p21\build.log` and `p21L\build.log`. **Not run**, because there is no stock.

## 6. Options offered at 5:50 PM, and the conductor's 5:52 PM ruling

I offered three options: (1) a hybrid splice of only the Java-built parts, (2) toolchain parity, (3) waiting for upstream. The ruling was: build b93-22 on the release stock first, then do option 1 as b93-23 in `D\build`, with one short browser start. Options 2 and 3 are parked.

## 7. Files and disk

- `D\build\src-b93-190-offline-sound.html` (122,398,304 bytes): the source-built page.
- `D\build\stock-b93-190-hybrid.html` (129,222,069 bytes, sha256 `5EEE78C6A9C50089C6D64A49365DA0A6DC4C6FE70C488D794FCB46EF4CB564E4`): the hybrid stock.
- `D\build\webcraft-v31-preview-b93-23.html` and `-lithium.html` (section 10).
- `SRC` worktree: 3.6 GB. It is kept, because it holds the engines and is needed to rebuild.
- **Deleted:** only `D\build\src-b93-190-site-fast.html` (122 MB). It was a byte-identical copy of the source page. No intermediate of mine was over 2 GB except the `SRC` tree, which must stay.
- Logs (all in `D\logs`):
  - `src-all.log`, `src-package.log`;
  - `splice-report.txt`, `splice-report2.txt`, `diffchunks.txt`, `diff3.txt`;
  - `splice-hybrid.txt`, `t397.txt`;
  - `src3a.stdout`, `src3a.console.log`.
- Build logs: `D\p22`, `D\p22L`, `D\p23`, `D\p23L` (each `build.log`).

## 8. Untested, and risks

- b93-22 has had no browser run by this chat. A separate chat tests it.
- b93-23 had one Lithium cold start to the lobby, plus 30 s in the lobby, under the harness (headless WebGPU reported `no adapter`, so it ran on WebGL2). Not checked:
  - the plain b93-23;
  - F5 / second start;
  - a world join;
  - multiplayer;
  - WebGPU on JJ's GPU.
- The hybrid's main engine was built with this PC's toolchain (Binaryen 134 -O3, TeaVM from ace3e3b). Its code section is 23.3 MB, against 24.9 MB in the release, so code generation differs even where the Java is the same. The interface (imports, exports, runtime.js) is identical, but behaviour differences outside patch 190 cannot be ruled out without a longer test.
- The hybrid engine has no WebGPU-specific gap. The release's own wgsl translator and WebGPU shaders stay in the page, because p-rest and the other non-engine chunks are the release's.
- Recipe 397 is mine. It only widens RLD1-396a's signature check and does not change RLD1's own recipe file.

## 9. b93-22 on the release stock (ruling step 1)

- Line: CR1's b93-21 line, then `OPT2-options-still-empty`, `RLD1-false-webgpu-reload` and `FRZ1-msdf-glyph-sdf`, in that order. PP3 was left out (not in the ruling).
- Built by `D\tools\build22.py plain|lithium` (stock `B8-b93\build\stock-b93-ota.html`, `REAPPLY_TAG_MODE=jvm`, tag `B93-22[L]`).

| | b93-22 | b93-22-lithium |
|---|---|---|
| file | `C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b93-22.html` | `C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b93-22-lithium.html` |
| bytes | 135,206,253 | 135,206,253 |
| sha256 | `F9FECC1445F2D5F4C56B50E577C868BF2CF8384B7CFC80CAB2C2686CF6ED3F02` | `1BD24A85D92E3D99E0BDCDDB42930CC4DD4485F56A8C05FB80A1F08A8292E37F` |
| recipes ok / FAIL / skip | 237 / 0 / 1 (`S1-023`, as b93-21) | 237 / 0 / 1 |
| ids | the first 230 are the same, in the same order, as `CR1\p21\build.log`, plus 8 new ones | the same against `p21L` |
| new 8 | OPT2-380a/b, RLD1-395 x2, RLD1-396 x2, FRZ1 x2: all `exact x1` | same |
| fuzzy (old recipes) | 60, the same as b93-21 | 61, the same as b93-21 |
| ports | 646 | 646 |
| syntax | `ok 11 scripts` | `ok 11 scripts` |
| cache key | `d2761b10..._ec3e505a331faa57_sound`, tag `wc-b19d0fc63a` | `..._7d24f81057844e0e_sound` |

WHAT-TO-TEST: `C:\Users\JJ\Desktop\Webcraft\v31-preview-b93-22-WHAT-TO-TEST.txt`. It covers settings sticking after F5, no Lithium reload to WebGL2, the faster font step, and that the first start is still cold.

## 10. b93-23: hybrid with patch 190 (ruling step 2)

**Splice** (`D\tools\splice_hybrid.py`, output `D\logs\splice-hybrid.txt`):
- The release page is kept, plus 5 parts from the source build:
  - `p-engine`, `p-engine-classes`, `p-engine-table` and `p-engine-wasm`, taken as they are (the same gzip format as the release). It checks that `p-engine-wasm` = gzip of `SRC\site\wasm-gc\classes263m.wasm`.
  - `p-wasm`, rebuilt in the release's format: `MCDC001` + raw deflate of an MCXZ001 archive `{'wasm': SRC\site\wasm-gc\classes263.wasm}`. That file is 29,980,038 bytes, the same as `SRC\build\engine\classes263.wasm` (process_engine's output), and its sha256 starts `6bbaf340813e34a7`. The round trip was checked.
- The cache key's engine part is the source build's own (`6bbaf340813e34a771ba33b3b1081f25`, = the sha256 prefix of the wasm). So a browser never reuses the release's cached engine.

**Glue and import check** (`D\tools\eng2.py`, `eng4.py`):
- `js_all:runtime` (the TeaVM wasm-gc runtime, the only place `callInFiber` appears) is **byte-identical** between the release page and the source page (13,141 bytes, 0 diff ops).
- Main wasm imports: 127 in both, **same module/field/kind in the same order** (teavmJso 90, teavmMath 14, teavm 8, wasm:js-string 7, teavmDate 4, teavmAsync 2, teavmConsole 2).
- Exports: 12 in both, the same set.
- Custom sections: only `teavm.runtimeImports` in both.
- Patch 190 adds no `@JSBody`, `@Import` or native method.

**RLD1-396a signature:**
- The new mod engine (`classes263m.wasm`, 60,158,106 bytes) does **not** have the release's 19 bytes. It has the same shape with other global indices at byte 50,630,472: `23 fc 9b 0a 41 ac 02 4e 0d 01 23 dd f1 04 41 02 48 0d 01`. That is the only `i32.const 300; i32.ge_s; br_if 1` in the file.
- New recipe `D\recipes\397-SRC3-rld1-sig-b93-190.json` (generator `D\tools\mk397.py`), 3 entries on `boot:6` after RLD1's 396. 396a's `find` now tries the release signature, then the new one. Both stay valid.
- Offline test `D\tools\t397.js` on the built boot6 (`D\logs\t397.txt`):
  - new engine: patched once at 50,630,472, `WebAssembly.validate` true before and after, and the second pass reports "already";
  - release engine: patched at 26,812,671 as before.

**Recipe build** (`build22.py` with `SRC3_STOCK` = the hybrid, `SRC3_EXTRA_DIRS=D\recipes`, tag `B93-23`):

| | b93-23 | b93-23-lithium |
|---|---|---|
| file | `D\build\webcraft-v31-preview-b93-23.html` | `D\build\webcraft-v31-preview-b93-23-lithium.html` |
| bytes | 134,726,826 | 134,726,826 |
| sha256 | `F70BB98A0AFA3CC5FDE6CD62E9023F63686D7231E264ADB00642BE2F41FDAB07` | `C3606F0BA407DF60ECF10E47F224C632D3C3032FD805B11350DF387481F20679` |
| recipes ok / FAIL / skip | 240 / 0 / 1 (`S1-023`) | 240 / 0 / 1 |
| SRC3-397 x3 | `exact x1` | `exact x1` |
| ports / syntax | 646 / `ok 11 scripts` | 646 / `ok 11 scripts` |
| cache key | `6bbaf340..._ec3e505a331faa57_sound` | `6bbaf340..._7d24f81057844e0e_sound` |

**Browser start src3a**:
- Setup: T21/RLD1's harness copied to `D\tools` (`p4go.py`, `p4-run.py`, `watch.py`, `locked.py`), with its own Chrome and profile `D\prof-src3a`, deleted after the run.
- Slot 1 was taken at 18:03:09 with 17.9 GB free and released at 18:05:58, with the 2-minute gap.
- Input: b93-23-lithium, all 140 jars plus FRZ1's `webcraft-awt-standins.jar` (`seeded 141 jars`). Logs: `D\logs\src3a.stdout` and `src3a.console.log` (6,256 lines).
- Start-up: page opened at 3.4 s, then GenericMessageScreen at 61.5 s, then the **PolyPlus lobby** (`PolyPlusLobbyScreen`, no overlay, LobbyScene showing) at **131.0 s, on a cold start**. It stayed 30 s in the lobby at 9.4 FPS. Peak renderer use was 6,064 MB, against 5,309 MB in the lobby.
- Patch 190 works:
  - `[webmods] A11/S8: 4 extracted resource pack(s) in the first resource load (4 added to options.txt)` at 32.5 s;
  - **one** `Reloading ResourceManager` in the whole run (41.2 s);
  - `[S8-213] options.txt at page open: not saved yet (first start)`.
- RLD1 works: `[RLD1] engine wasm: ... patched at byte 50630472`. Eval `{"patched":1,"already":0,"seen":1,"at":50630472}`, `webgpuFailed` null, URL without `webgl=1`, `navigated` only once (no reload).
- FRZ1: `[FRZ1] stbtt_GetGlyphSDF: 188 call(s), computed 188 ... 6060 ms` on this cold start.
- No `construction failed`, `Repeated startup`, `LinkError`/`CompileError` or `WebGPU failed`.
- The 54 errors are the offline sandbox's network refusals (OneConfig downloads), GammaUtils' GUI provider and similar mod lines.
- Shots: `D\shots\src3a-lobby0.png`, `src3a-lobby1.png`. Both show the OneClient lobby with the Agree card.