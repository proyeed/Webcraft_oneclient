# FRZ1: walksy MSDF start-up freeze in the stand-ins' stbtt_GetGlyphSDF (item it_2c22025e)
Worker: kirocrew-worker, 2026-12-27, 5:10-5:45 PM PST. `F` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\FRZ1-msdf-glyph-sdf`.
No Desktop file, shared jar or other chat's folder was edited.

## Result in one paragraph
On a cold start the walksy SDF set now takes **16.3 s** in the browser, measured by the code's own timer. Before, the S15 sampler put it at
about 40 s. The second resource pass of the same start takes **33 ms**, and every later start (after F5) takes **38 ms**, because each
result is kept in a checked cache under `config/`. The SDF bytes are **byte-identical to the desktop's native stb_truetype** (LWJGL 3.4.3
`lwjgl_stb.dll`) on all 285 walksy glyphs and on 475 more TTF/OTF glyphs. Jar: `F\webcraft-awt-standins.jar`
(sha256 7850A4123C501BFCAA8F309C291FBA2B8B2186DC85DD169DD70502A1E82EBB94). Build wiring: `F\recipes\390-FRZ1-standins-fast-sdf.json`.

## 1. Cause, measured
- **Caller:** WalksyLib 2.0.7 `Fonts.load()` builds 3 fonts, `sfpro_display`, `_medium` and `_bold`, all **.otf (CFF)**.
  `MsdfFont$Builder.buildFromFont` (javap output in `F\walksy\builder.javap.txt`) calls `stbtt_ScaleForPixelHeight(info, 128)` and then,
  for codepoints 32..126 (`MsdfFont.ASCII_PRINTABLE`), `stbtt_GetCodepointSDF(info, scale, cp, padding 12, onedge 128,
  pixel_dist_scale 10.625f)`. It packs the results into the SDF atlas texture.
- **Size:** 285 calls, 282 non-empty (the 3 spaces are empty), **1,947,360 SDF pixels** per build. A cold start built the set twice,
  once per resource pass.
- **The old stand-in** (`webcraft-A\standins\src-lwjgl\org\lwjgl\stb\STBTruetype.java`, in `P1-preview\webcraft-awt-standins.jar` sha256
  2DEB14B3...) did not use stb's algorithm. It flattened every curve into lines at a flatness of 0.1 px. For every pixel it looped over
  every line, for both the distance and the winding. HotSpot: 1,026 ms cold and 714 ms warm. `java -Xint`: 15.9 s.
  Browser (T21 t21a, sampler): about 40 s of the 75.5 s task that started at 49.9 s.

## 2. Ruling check: what desktop really shows for the .otf round letters (conductor's 5:28 PM question)
- **Native stb on these fonts:** stb_truetype's `stbtt_GetGlyphSDF` (v1.26-1.28, `F\ref\stb_truetype.h` lines 4515-4880) handles only
  `STBTT_vline` and `STBTT_vcurve`. It **skips `STBTT_vcubic`** in both the distance and the inside test. LWJGL 3.4.3's real
  `lwjgl_stb.dll` does the same (proof in section 4), so the desktop's SDF atlas for round SF Pro glyphs is mostly black with stray bars.
  See `F\shots\sdf-native-vs-old-vs-new.png`: row 1 is native, row 2 is the old stand-in, row 3 is FRZ1.
- **Where desktop draws that atlas:** WalksyLib bytecode, `F\walksy\msdffont.javap.txt`:
  - `MsdfFont.extract(...)` calls `bitmapFor(size, pose)` first.
  - `bitmapFor` calls `getBitmapAtlas(size)`. That returns null only when `ttfInfo == null` or when
    `max(1, round(size * DevicePixels.perLogicalY())) > 160`.
  - `buildFromFont` passes the STBTTFontinfo as `ttfInfo` (the builder's `MsdfFont.<init>` call, `aload 4`). Only `buildFromJson`
    passes null.
  - The bitmap atlas (`BitmapFontAtlas.create`) rasterizes with `stbtt_GetCodepointBitmap`. stb's rasterizer flattens cubics, so
    the letters come out intact.
  - **So on desktop, SF Pro text up to 160 device pixels tall (all normal UI text) comes from the bitmap atlas, with intact round letters.
    Only text taller than 160 device pixels uses the SDF atlas, with native stb's broken round letters.**
- **Choice:** match desktop exactly, meaning native-exact SDF bytes. Normal-size text does not go through `stbtt_GetGlyphSDF` on either
  side, so it looks the same as before and as on desktop. Text above 160 px now shows what desktop's native stb shows. The old stand-in
  differed from native on 162 of 285 glyphs (600,539 pixels, up to 255 apart), so it drew huge walksy text better than desktop does.
- The frz1c screenshots show the walksy/OneClient text intact after the change: `F\shots\frz1c-lobby0.png` (cold start) and
  `frz1c-lobby1.png` (after F5, served from the cache).

## 3. The fix
`F\src\org\lwjgl\stb\STBTruetype.java` is a copy of the A stand-in source with only the SDF part changed. The original is kept as
`F\src\STBTruetype.java.orig`. `F\src\org\lwjgl\stb\SdfCache.java` is new.
- **A port of stb's `stbtt_GetGlyphSDF`** that works on the unflattened outline:
  - the box comes from `stbtt_GetGlyphBitmapBoxSubpixel`; an empty box returns NULL with zeroed outputs;
  - `scale_y = -scale`, eps is 1/1024, and stb's `precompute` is kept;
  - stb's float expressions run in stb's order;
  - `(float)Math.sqrt/pow/acos/cos` stand where stb calls the double C functions, and `fmod` is `%` on double.
- **Speed-ups that cannot change a byte:**
  1. *Winding split by row.* In `stbtt__compute_crossings_x` the ray's y, including the 0.01 nudge, is the same for a whole row. So each
     line crossing and each quadratic hit is computed once per row. Per pixel only stb's compares remain, with the same floats.
  2. *Exact box skip in the distance loop.* Vertices are visited in stb's order. A vertex is skipped only when the pixel is farther than
     `min_dist * 1.0001 + 0.001` from the vertex's box. Every candidate that vertex could add lies inside its box, so it could not lower
     `min_dist`. Only vertices that stb's loop reads are listed.
  3. The field is built in a `byte[]` and copied into the `memAlloc` buffer with one `put`.
- **Cache (`SdfCache`).** Each result is written to `config/webcraft-stbsdf-v1/<font key>/<glyph>-<scale bits>-<padding>-<onedge>-<dist bits>.sdf`.
  - Webcraft keeps `/config` between starts (WebSaves). The 282 files take 463 KB, deflated.
  - Font key: the length and CRC32 of all of `info.data`, plus the font offset.
  - A file is used only when its header matches the whole key and the box, and the inflated pixels match the stored CRC32. Otherwise the
    field is computed live and rewritten.
  - Tested offline: one byte flipped, one file truncated and one file deleted. All 3 glyphs were recomputed, and the output stayed
    byte-identical to native.
  - Bump `SdfCache.VERSION` if the SDF code ever changes.
  - The code prints one console line per 94 calls: `[FRZ1] stbtt_GetGlyphSDF: N call(s), computed C (px, ms), read from ... H (ms)`.
- **Not done:**
  - A Web Worker: walksy needs the result synchronously inside `MsdfFont$Builder.build`.
  - Shipping precomputed fields: the cache is filled from the live computation only.

## 4. Identical-output proof
`F\tools\SdfDump.java` makes walksy's exact calls. It is compiled once against real LWJGL plus the dll (`F\tools\cls-real`) and once
against the stand-in (`F\tools\cls-stand`). `F\tools\cmp.py` compares the box and every byte.
| set | glyphs | pixels | FRZ1 vs native stb |
|---|---|---|---|
| walksy: sfpro_display, _bold, _medium .otf | 285 | 1,947,360 | **285 byte-identical, 0 pixels differ** (live, from the cache, and with a damaged cache) |
| Inter-Regular, Poppins-Regular, Poppins-SemiBold .ttf (quadratic curves), Minecraft-Regular, Minecraft-Bold .otf | 475 | 3,044,270 | **475 byte-identical, 0 pixels differ** |
On the extra set the old stand-in had 172,975 pixels off by 1 or 2. The check was rerun against the built jar.
Limit: identity is proven on HotSpot. The browser JVM rounds floats through `Math.fround`, but no SDF bytes were dumped in the browser.

## 5. Timings
Offline, walksy set:
| | HotSpot cold | HotSpot warm | `java -Xint` |
|---|---|---|---|
| old stand-in | 1,026 ms | 714 ms | 15,872 ms |
| native stb (dll) | 92 ms | - | - |
| FRZ1 live | 130 ms | 74 ms | 1,181-1,447 ms |
| FRZ1 from cache | - | - | 81 ms |

Browser: `webcraft-v31-preview-b93-21-lithium.html`, all 140 jars plus the stand-ins jar, headed Chrome, clean profile.
| run | jar | SDF time | lobby |
|---|---|---|---|
| T21 t21a (before) | P1-preview | sampler: about 40 s in pass 1, plus part of an 18.8 s task in pass 2 | 328.8 s (with a WebGPU-failure reload) |
| frz1a | FRZ1 v1 | sampler: 16.5 s in pass 1, 3.4 s in pass 2 | 194.5 s, no reload |
| frz1b | v2 (bulk copy) | sampler: 17.2 s in pass 1, 4.9 s in pass 2 | 213.8 s |
| **frz1c cold** | final (cache) | **timer: 16,346 ms for 282 computed; pass 2: 282 read in 33 ms** | **197.8 s** |
| **frz1c after F5** | final | **timer: 282 read in 38 ms, 0 computed** | **103 s after the reload** (T21 after F5: 124 s) |

- In the browser the live field costs about 8 µs per pixel. That is roughly 10x what `-Xint` predicts, so most of the remaining cold
  cost is the browser JVM's own speed, not the algorithm.
- The other leaders of the same long task are separate items: Lithium `naiveInitializeData` at 26-30 s, and quick-pack
  `FontSet/FontManager` at about 18-20 s.
- Logs: `F\logs\frz1a|frz1b|frz1c.console.log` and `.stdout`. Slots: lock-events show frz1a on slot 2, frz1b on slot 3 and frz1c on
  slot 1. Each started at 10 GB or more free, and each was released with the 2-minute gap. Only the harness's own Chrome was used, and
  its profiles were deleted.

## 6. Files
- `F\webcraft-awt-standins.jar` (80,414 bytes, 45 entries): the shared P1-preview jar with `org/lwjgl/stb/STBTruetype.class` and
  `STBTruetype$Shape.class` replaced and `SdfCache.class` added. The other 42 entries are copied byte for byte by `F\tools\mkjar.py`
  (temp name, then rename).
- `F\recipes\390-FRZ1-standins-fast-sdf.json`: 2 entries on `jvm:js_translator.js`. Its generator and checker is `F\tools\mk390.py`.
- Other folders:
  - `F\src`: source.
  - `F\classes`: compiled classes.
  - `F\tools`: SdfDump, cmp.py, sheet.py, mkjar.py and mk390.py, plus the copy of T21's harness.
  - `F\out\*.bin`: SDF dumps.
  - `F\ref\stb_truetype.h`: stb source.
  - `F\walksy`: WalksyLib font classes, javap output and the .otf fonts.

## 7. How the next Desktop build picks it up
- Builds ship the stand-ins jar through recipe 260 (B93-10), which embeds the P1-preview jar as base64. **Add `F\recipes` to the recipe
  folders after `B93-10-lobby-render\recipes`.**
- Recipe 390 then replaces 260's embedded base64 with FRZ1's jar. Its anchor is `var s="<2DEB14B3 base64>"`, count 1. It also changes
  260's console line to name the new sha256 and size.
- Checked on the built translators `OPT1-empty-options\scratch\x1L` and `B93-16-squish\x15L`: each anchor appears once, and the swapped
  base64 decodes to FRZ1's jar exactly.
- Tests that seed the stand-ins as an extra jar should use `F\webcraft-awt-standins.jar` instead of the P1-preview copy. Recipe 260 then
  adds nothing.
- **Rebuild steps,** for when 260 or the shared jar changes:
  1. `javac -nowarn -cp <webcraft-A\standins>\classes\lwjgl;<...>\classes\stubs -d F\classes F\src\org\lwjgl\stb\STBTruetype.java F\src\org\lwjgl\stb\SdfCache.java`
  2. `python F\tools\mkjar.py`
  3. `python F\tools\mk390.py <built js_translator.js>`

Not checked: SDF byte identity inside the browser JVM. Risks:
- The new jar's sha256 changes the S14 compile-cache key for this jar, so the first start re-translates it once.
- After a VERSION bump, the old cache folder (463 KB) stays in `/config`.
- Huge walksy text (above 160 device px) now looks like desktop's native stb output (section 2).
