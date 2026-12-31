# CMP1: the "Compiling mods" step on b93-32, and recipes 645 + 646 (item it_042ae503)

Worker: kirocrew-worker, 2026-12-28, 11:38 AM to about 12:15 PM PST. `D` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\CMP1-startup-compile`, `H` = `...\webcraft-goal\handover`.
Offline only (JJ is online): no browser, no CDP, no InitTest. Everything was written in `D`. No other task's file was edited; `reapply.py` and the weave-cache key were not touched. No mod, mixin or feature is switched off, skipped or stubbed. Nothing was copied to the Desktop.

## 1. Short answer

- **What JJ sees as "compiling"** is the loading-screen step set by `_t("Compiling",45)` in `js_boot_main` (S11 calls it `step: Compiling mods`). It lasts from page open until `_t("Starting",100)`, after the TeaVM engine is loaded. In T29's Lithium run (`H\T29-b93-29-test\logs\t29L.console.log`) it takes **about 33 s cold and about 23.6 s after F5** on our PC.
- **Translating Java to JS is a small part of it.** In S21's whole-start profile, the method compiler `jn` (which also contains the `new Function` call) is **0.76 s inclusive** in this window, and class definition's own cost is 0.15 s. Most of the step is the Mixin weave, which is Mixin/ASM's own Java code plus runtime overhead (S33: flat, no function over 0.6 s).
- **The fix: a repeated JS inflate on the main thread.** On every start, the translator's zip reader inflates each mod's nested jars (`META-INF/jars/*.jar`, function `V` -> `Jo` -> `u`) to find nested mods. `u()` sends an entry to the page's own wasm inflater (`__mcWebSimd.inflateJs`) only when it is 4 MB or smaller. Bigger entries go to the JS inflater `Po`, which is about 2.5x slower. In the S21 profile, `Po` takes **610 ms of main-thread time in one burst** about 2-3 s after page open, inside the Compiling step.
  - **Recipe 645** (translator only) sends every entry that fits the wasm inflater's 32 MB space to it. Eight nested jars of 4.4-13.9 MB move to wasm.
  - **Recipe 646** (after 645) gives an entry too big for the 32 MB space its own wasm memory for that one call, released right after. This covers smartsearch's `onnxruntime` (78 MB) and `tokenizers` (41 MB) jars.
- **Same results:** on all 339 nested-jar and over-4 MB entries of JJ's 140 jars, the output of `u()` is **byte-identical to Node's zlib** for old b93-32, 645 and 645+646, and for the exact built translator + kernels of the 645+646 Lithium page. Three broken versions are caught: 334, 334 and 5 bad entries.
- **Saving (estimate, section 4):** 645 alone saves about 0.13 s per start on our PC (about 0.5 s on a Chromebook at 4x). 645+646 saves about **0.37 s on our PC, about 1.5 s on a Chromebook**, on cold starts and on later starts, because this inflate runs on every start. 646 also speeds up the later inflate of PolyPlus natives and the SmartSearch model (about 47 s into the start, after this step).
- **Bigger levers outside this item** (section 6): every new preview starts the weave cold because of the cache tag (S35's line), 326 plugin-forced re-weaves on warm starts, and live Mixin setup.

## 2. The Compiling step, measured (T29 Lithium, our PC, 141 jars)

| part | cold | after F5 | source |
|---|---|---|---|
| page open, jar list, nested-jar inflate, Fabric plan (`[mods] client ... parts are here`) | 2.2 s on the mods clock (log 6.0 s) | 2.4 s | t29L lines 26, 6906 |
| Mixin setup (live: 79 plugin configs) | 5.0 s | 4.8 s | lines 909/911, 7779/7781 |
| Mixin apply | 14.9 s (1737 live transforms) | 8.5 s (991 from the weave cache, 746 live) | same |
| after the weave to `started with 363 mod(s)` | 2.7 s | 1.9 s | lines 947, 7819 |
| Vanilla bootstrap (registries) | 3.2 s | about 2 s | lines 1038-1040 |
| **whole step (page open to `Starting Minecraft`)** | **about 33 s** | **about 23.6 s** | S11 stall lines 1810, 8617 |

S21 profile (`H\S21-b93-startup-profile\logs\s21prof1.cpuprofile`, b93-27 Lithium, tools `D\tools\own.py`, `nb.py`, `hist.py`; outputs in `D\logs\`):
- `jn` (compile Java method to JS) inclusive: **764 ms** from Chrome start to 33.5 s, and 4.37 s over the whole start (`under-jn-compile.txt`, `under-jn-whole.txt`).
- `defineClass`'s own work, not counting nested loads: 146 ms. `_onDefineClass`'s own work: 24 ms.
- `Po` (JS DEFLATE): **610 ms self, all in the second 4.0-5.0 s after Chrome start**, called from `V` -> `Jo` -> `u`. Another 210 ms comes at 47 s. In the same window the wasm `inflateJs` takes 4 ms.

## 3. Recipes

| file | sha256 | bytes | entries |
|---|---|---|---|
| `D\recipes\645-CMP1-inflate-wasm-cap.json` | `228A21CE37D298C1592E4B3C50B49D8270B98C9FEBD2BFCFE1784D739CF6929A` | 539 | `CMP1-645-inflate-wasm-cap` (`jvm:js_translator.js`) |
| `D\recipes\646-CMP1-inflate-big-entry.json` | `D02DD0E995A1F61B7AD7DB3D87AFF9C23FCF82DB3643C16EAAFFD5D8AE28EB7E` | 1,253 | `CMP1-646a-inflate-big-entry-own-memory` (`js_all:js_simd_kernels.js`), `CMP1-646b-inflate-big-entry-route` (`jvm:js_translator.js`, anchors on 645's text, so **646 must come after 645**) |

Generators: `D\tools\mk645.py`, `D\tools\mk646.py`. Each asserts its anchors x1 and that the new names are unused.

**645.** In `u(e,t)`, the condition `0<t&&t<=4194304&&e.length<=4194304` becomes `0<t&&e.length<=33488896&&t<=33554432-(16463+e.length&-16)`. This is exactly when `inflateJs` can place the input at 16448 and the output at `w=(16463+len)&-16` inside its 32 MB space, so it never starts an inflate it has to give up. Everything else in `u` is unchanged: the `byteLength===t` check, the `try/catch`, and `Po` for everything else. A Console line is printed once: `[CMP1] zip inflate: entries that fit the 32 MB wasm inflater use it ...`.

**646a.** At the top of `inflateJs`: when the expected size `Q` is known and the entry does not fit the 32 MB space, but input + output fit in 256 MB, the entry runs in a new `WebAssembly.Memory` sized for that one entry (`initial = (w+Q+65535)>>>16` pages). It uses a new instance of the same wasm module and the same call `wasm_inflate(16448,B,w,Q,g,64)`. The output is copied out with `slice`, and the memory is dropped when the call returns. Any failure returns `null`, so `u` falls back to `Po` exactly as before. A Console line is printed once: `[CMP1] wasm inflate: an entry too big for the shared 32 MB space (N bytes) ...`. **646b** widens `u`'s limit to `t<=268435456-(16463+e.length&-16)`.

Why the results are the same: DEFLATE decoding has exactly one correct output. Both inflaters are checked against zlib below, and `u` still accepts a wasm result only if its length equals the stored size. Otherwise, or on any error, it uses `Po`.

## 4. Proof and numbers (offline)

**Harness** `D\tools\h645.js`, run with KiroCrew.exe as Node:
- It loads the real b93-32 translator with one test-only export line (`globalThis.__cmpU=u,__cmpPo=Po`, not in any recipe).
- It loads the page's own `js_simd_kernels` with its wasm, taken from the page's `p-rest` archive (`D\tools\rest.py` -> `D\src\rest\wasm_b64_js_simd_kernels_0`, 100,778 bytes).
- It runs `u()` on the corpus and checks each output's sha256 against `zlib.inflateRawSync`.

**Corpus** (`D\tools\corpus.py` -> `D\logs\corpus.bin`, `corpus.txt`): every nested jar at any depth and every entry over 4 MB in `C:\Users\JJ\Desktop\OneClient_Decompile\input_mods` (140 jars, 347 nested jars walked), 339 entries.

| run (best of N) | bad | `u()` all 339 | 14 entries > 4 MB | all nested jars | log |
|---|---|---|---|---|---|
| old b93-32 | 0 | 1,746 ms | 1,548 ms | 1,040.6 ms | `logs\h-old.txt` |
| + 645 | 0 | 1,469 ms | 1,275 ms | 834.8 ms | `logs\h-new.txt` |
| + 645 + 646 | 0 | 787 ms | 597 ms | 520.1 ms | `logs\h-new646.txt` |
| built 645+646 Lithium page (translator + kernels from the page) | 0 | 743 ms | 560 ms | | `logs\h-builtbL.txt` |
| 646b with the old kernels (646a missing) | 0 | | | | `logs\h-646b-oldkernel.txt` (falls back to `Po`, safe) |
| mutant A (645, output shifted 1 byte) | **334** | | | | `logs\h-mutA.txt` |
| mutant B (645, 1 bit flipped mid-entry) | **334** | | | | `logs\h-mutB.txt` |
| kernel mutant (646a, output read 1 byte late) | **5** (the 5 entries over the 32 MB space) | | | | `logs\h-kmut.txt` |

Per entry (Node ms, old -> 645 -> 645+646):
- `ui-1.9.5` 61.1 -> 23.2 -> 23.3
- `foundation-desktop` 48.4 -> 19.6 -> 16.8
- `lucene-core` 45.4 -> 17.2 -> 17.7
- `internal-1.9.5` 39.6 -> 16.2
- `ui-desktop` 36.0 -> 14.4
- `runtime-desktop` 20.6 -> 8.4
- `rxjava` 20.4 -> 8.1
- `eos` 17.7 -> 7.0
- `onnxruntime` 368.6 -> 342.8 -> **136.5**
- `tokenizers` 184.3 -> 184.6 -> **84.1**

The 4 large non-jar entries (PolyPlus natives, SmartSearch model) are not inflated in this step. They go from 706 to 267 ms with 646.

**Estimate for the browser.** The JS inflater's share of the nested jars over 4 MB is 842 ms in Node.
- With 645 it becomes 667 ms (-21%).
- With 645+646 it becomes 330 ms (-61%).

Applied to the 610 ms `Po` burst in the S21 browser profile, that is about **-0.13 s (645)** and about **-0.37 s (645+646)** of main-thread time on our PC. At S6's 4x Chromebook throttle that is about 0.5 s and 1.5 s. It applies to cold and later starts alike. This assumes the burst is these nested jars: `V` is its only caller in the profile, and the burst lines up with `parts are here`. A browser run is needed to confirm (section 7).

**Builds** (`D\tools\build.ps1 -kind lithium|plain [-with646]`, B32's line with `D\r645` and `D\r646` added at the end):

| page | file | bytes | sha256 | ok/FAIL/skip | syntax |
|---|---|---|---|---|---|
| b93-32 + 645, Lithium | `D\build\webcraft-v31-preview-b93-32-cmp1-lithium.html` | 134,739,547 | `13C39C9E1CD041CA90EE3797C62F14D0227650B7E12B9EF587D111F812AF827E` | 311/0/1 | ok 11 scripts |
| b93-32 + 645, plain | `D\build\webcraft-v31-preview-b93-32-cmp1.html` | 134,739,547 | `FF3B656915ABB755EB6032F9876DBEFB297E7A12EACB83DE2CF249D82A8D69CE` | 311/0/1 | ok 11 scripts |
| b93-32 + 645 + 646, Lithium | `D\build\webcraft-v31-preview-b93-32-cmp1b-lithium.html` | 134,739,760 | `964C430806A98B2E39FFFECBB71E5F6F580251AA677D972D3FCD2B6F072A2875` | 313/0/1 | ok 12 scripts |
| b93-32 + 645 + 646, plain | `D\build\webcraft-v31-preview-b93-32-cmp1b.html` | 134,739,760 | `B80413C38BB5B47822DD919ACEAE69C0464AF004B2E0AEC6D266BC47C1963C66` | 313/0/1 | ok 12 scripts |

- The only skip is `S1-023`, as in b93-32. All CMP1 entries are `exact x1`.
- Page diffs:
  - `logs\pagediff-*.txt` (B32's `pagediff.py`): b93-32 -> cmp1 differs only in `p-jvm`/`js_translator`, and equals b93-32 + 645 after cache-tag normalisation.
  - `logs\pd646-*.txt` (`tools\pd646.py`): cmp1 -> cmp1b differs only in `js_translator` (= + 646b) and `js_simd_kernels` (= + 646a, byte-equal).
- `node --check` exits 0 on every changed member of all 4 pages (`logs\nodecheck.txt`).
- The cache tag changes (lithium `wc-e51dac118c` -> `wc-2ada4f2ff2` -> `wc-d991f20385`), as with any `jvm:` recipe. So the first start of a build that adds these recipes weaves cold once, as every new preview does today. 646a is a `js_all` recipe and does not change the tag.

## 5. Memory (matters on 4 GB Chromebooks)

- **645:** the shared inflater memory can now grow to 32 MB and stays for the page's life. Before, entries of 4 MB or less kept it at about 8.4 MB. That is up to +24 MB per realm that reads nested jars (the page, and the server worker if it runs the same reader).
- **646:** a one-shot memory per big entry: input + output, about 103 MB for `onnxruntime`. The copy of the output (78 MB) is kept as before. The 103 MB is garbage as soon as the call returns. The peak at 2-3 s into the start is therefore about +100 MB for a moment, far below the pack's later peak of about 5 GB. If a browser run shows memory pressure at that point, fold in **645 alone**: it is complete without 646.

## 6. Larger levers, not in this item (with numbers)

1. **Every new preview starts the weave cold**, because the cache tag includes every `jvm:` recipe: 14.9 s apply instead of 8.5 s, plus about 7 s for the server worker. This is S35's line (`reapply.py` tag); I did not touch it. 645 and 646b change the tag like any translator recipe.
2. **326 targets are re-woven on every warm start** because their config's plugin has a real pre/postApply. That count was 159 in S14's scan; `mixins.polydium.json` is now on the list (`t29L` line 7780). These callbacks have to run live (S14 F2).
3. **Mixin setup (5 s) runs live** because 79 configs have plugins (S14 F4).
4. **646 could also cover the server worker's reads and later reads** with no change: it sits in `u()`, which every zip read goes through.

## 7. Needs a browser run

1. On the cmp1b Lithium page, run a cold start and an F5 with the S21 profiler. Expect `Po` self at 2-3 s after page open to drop from about 610 ms to about 0-60 ms, and `inflateJs` to rise. Expect the two `[CMP1]` lines once each, and the same `[mods] client ... parts are here` count (143 mod files) and `started with 363 mod(s)`.
2. JS heap and wasm memory around 2-5 s, cmp1b vs b93-32 (section 5).
3. Pair a before and an after start under the same PC load, and record it in a HANDOVER, as usual.

Not checked: any browser run, and the server worker's use of `u()`. The saving is an estimate from Node timings scaled to the browser profile. Risk: the 32 MB of memory that 645 keeps, and the brief extra memory 646 uses at peak (section 5).
