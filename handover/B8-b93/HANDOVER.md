# B8: preview b93-1 = b90-7's full set rebased onto Webcraft 26.3.3-beta.93 (+ C9 worldgen, + C10 sky-only fix) (item it_77111498)

Written 2026-12-27 about 10:00 AM PST. `B` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B8-b93`.
**Static checks only. b93-1 has not run in a browser** (JJ is online and tests himself). beta.90 files were not touched
(`B90-beta90\...`, `LO1-leftout-mixins\eng90\...` are still the beta.90 reference for other tasks).

## Files (Desktop, new; b88 and all b90 files untouched)

| file | bytes | sha256 |
|---|---|---|
| `C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b93-1.html` | 134,831,939 | `8E9CAA85F4FF357B3E2A049174E1D2FAB19C77FB1B90457019CD8ADE40FDE299` |
| `C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b93-1-lithium.html` | 134,833,303 | `7AB8AEF201D24CA92537CB4953F4716872639DD0062DB25ABBB7F93C79462C78` |
| `C:\Users\JJ\Desktop\Webcraft\v31-preview-b93-1-WHAT-TO-TEST.txt` | 17,554 bytes | plain words; FIRST CHECK near the top = ground on the test server (relay `ws://127.0.0.1:8765/socket/`, `localhost:25599`); then b90-7's main join/ground test and checklist |
| stock beta.93 (reference) | `B\build\stock-b93-ota.html`, 129,701,592 | `9D440F99FDD65F81597603E4FF771FE4E4AB96224319938E36F79ABC3ED7771E` |

Build copies and logs: `B\p1\` (`build.log`), `B\p1L\` (`build.log`).

## 1. Getting beta.93 (same way as beta.90)

- `https://chiikabu.moe/dl/ota/manifest.json` -> `B\ota\manifest.json`: version `26.3.3-beta.93`, releaseDate 2026-12-27, sound cache key
  `d2761b10ba84c599df30e1b76011d7c0_c24dc8bba367abfb_sound`. **Ed25519 signature verifies** with the release key
  (`B90-beta90\tools\verify_manifest.mjs B\ota\manifest.json B88-beta88\ota\pubkey.txt` -> `true`).
- All 15 chunks fetched and sha256-checked (`B\tools\fetch93.py` = fetch90 with the version/folder changed) -> `B\ota\b93-chunks\`.
  Changed vs beta.90: p-boot, p-engine, p-engine-classes, p-engine-table, p-engine-wasm, p-jvm, p-ppmd, p-rest, p-wasm.
- Stock HTML: `B90-beta90\tools\build_stock70.py B90-beta90\build\stock-b90-ota.html B\ota\manifest.json B\ota\b93-chunks B\build\stock-b93-ota.html`
  (what Webcraft's in-place updater would load) -> version 26.3.3-beta.93, engine d2761b10ba84.
- Engine classes of beta.93 for javap: `B\eng93\engine-classes\` (gunzip of p-engine-classes + `LO1\tools\unpack-all.cjs`, 20,430 classes).
- Source: GitHub `chiikabu/webcraft` main fetched into `B88-beta88\src` as branch `b93` (head `ace3e3b` "Release 26.3.3-beta.93 (#167)",
  parent `b7d12dd` "Fix infinite recursion in Gson JsonParser lenient fallback (#275) (#166)"). Diffs vs beta.90 (`7b25873`): `B\build\patches.diff`,
  `translator.diff`, `java.diff`, `js-other.diff`. Scripts of stock beta.93: `B\x93\` (`B90-beta90\tools\extract.py`).

## 2. What changed beta.90 -> beta.93 that touches our recipes/ports

Upstream commits: #156 (pre-filter desktop-only mods), #157 b91, #158 Sound Physics audio burst, #159 Nether hitch, #160 offline packing / mod
loading / chunk builds with optional Rust helpers, #161 OneClient full modpack blockers (versions cap, spark, Tekst, PolyPlus), #162 mod-compile
failure reload loop (IDB quarantine + bounded retry guard), #163 mod compilation / mixin apply / warm boot speed, #164 b92, 51680d7 26.3 performance,
#166 Gson lenient fallback recursion, #167 b93.

**Engine (Java) classes:** byte-compare of all 20,430 classes: only 4 changed, all Webcraft port bodies, **member lists identical** (javap -p diff empty):
`port/net/minecraft/client/renderer/LevelRenderer`, `port/.../SectionOcclusionGraph` (twin), `port/.../chunk/SectionRenderDispatcher`,
`port/net/minecraft/world/level/levelgen/NoiseBasedChunkGenerator`. No class added, removed or renamed. Checked targets in them:
- `SectionRenderDispatcher.web263EnqueuePump()` still has exactly **1** `Executor.execute(Runnable)` (C8's beta.90 builder port target).
- `LevelRenderer` port: `PreparedFrame.hasAnyOutline` 1, `currentFrameRendersEntityOutline` 8, `executeSolid` 3, `blitEntityOutline` 1 (same as beta.90; P6 EntityOutlineGate, Polydium sky/outline ports).
- `SectionOcclusionGraph`: no own `Executor.execute` (same as beta.90); C8's full-update dispatch is recipe 101 in the translator and applies.
- `Minecraft` (OneConfig FramebufferRenderEvent port, Ixeris/PolyCompose/WalksyLib frame ports on `web263RenderFrame`) is unchanged.

**Translator / scripts:** minified names changed widely (+1,217 lines in the readable translator). Main structural change for us: the class-constant
remap scan (`Ie`/`Xe` with `hr(t,"...")` checks) became a WebAssembly trie scanner (`function tt`, marker lists `l(1,"...")` and array `a=[...]`),
and its wasm blob sits where the old anchor ended. Others: worker engine data now has cached/uncached branches (`jars:_` twice); mod-boot code
moved; Modrinth limits got a version list in between; OpenAL boot slot renamed; #163 adds its own parent-mixin-config reuse (`Ue`); #162 adds a
bounded retry guard (`uo`) to the isolation reload.

**For the other tasks (C9 worldgen, C10 sky, anyone writing beta.90 ports/recipes):**
- Class bytes: only the 4 port classes above changed, signatures identical. Re-check any injector whose INVOKE/FIELD point is inside
  `SectionRenderDispatcher`, `SectionOcclusionGraph`, `LevelRenderer` or `NoiseBasedChunkGenerator` port bodies against `B\eng93\engine-classes`.
- Recipes: never reuse a beta.90 minified name in a replacement without checking beta.93 (examples found here: bytecode decoder `Ft`->`Wt`,
  interpreter step `ha`->`Sa`, class parser `un`->`cn`, class remap `Xe`->`tt`, SRG set `Tt`->`Et`, runtime `T`->`E` in the input-hook block,
  nest class lookup `yt`->`Ot`, natives runtime `Z`->`U`). `B\tools\ctxmap.py <recipedir>` lists names that changed around each anchor.

## 3. Recipes rebuilt for beta.93 (`B\tools\rebase93.py`, run on `B\recipes` and `B\recipesL`, copies of B6's `recipes6`/`recipes6L`)

| recipe | b93 problem | done |
|---|---|---|
| 010 `tr-gpu-ports-classload` | anchor `}):n}function Ie(...)` gone (wasm scanner blob in between) | split: `tr-gpu-ports-reloc-b93` (GPU relocations + 26.3 device names + `@@PORT_BLOCK@@` + byte-search helper, at `}):n}let w="`) and `tr-gpu-ports-classload-b93` (`webcraftSourcePort(t)` + GUI-graphics flag at the start of `function tt`, beta.93's class remap, like Ie/Xe before) |
| 010 `tr-remap-trigger-1`, `-2` | `hr()`/`indexOf` trigger chains gone | `RedStoneWireBlock`, `DynamicUniforms` added to the scanner's class marker list `l(1,...)` and to the constant array `a=[...]` |
| 010 `tr-server-roots-def` | anchor function moved | defined before `function ys(a)`; loader factory `Xl`->`Ts` |
| 010 `tr-server-jars` | engine-data object has two branches | `jars:webcraftServerJars(i,_)` in both (count 2) |
| 010 `modrinth-size-limits` | version array between the limits | new regex keeps the array |
| 010 `openal-source-cap` | binds ambiguous | beta.93 names (`e_`, `C` source map, `$` constants, counter `g`) |
| 050 `A2-narrator-speech-synthesis`, U1-071 `x4-browser-speech-native` | binds matched 4-5 scopes | names of the enclosing beta.93 scope (`z`, `U`, `G`, `xc`) |
| 060 `S2-060-interp-leaf-def`, 100 `S3-100-cha-safe-def` | `function ha(l,t,F,V)` renamed | anchored on `Sa` (S3 after S2's insert); decoder call `Ft(` -> `Wt(` |
| 196 `A15-196-isolation-keeps-start-count` | #162 rewrote the isolation return | same job on the new code: `&&uo(O)){... return oo(0),` -> log line, no counter reset (A13 192's per-page counter keeps counting) |
| 160 `S5-160-hold-finds-nest-readers` | anchor ok, body name stale | `yt(ci)` -> `Ot(ci)` (found by ctxmap) |
| C8 101 `C8-c2me-fullupdate-dispatch-b90` | anchor ok, body names stale | `un(Xe(..,Tt..))` -> `cn(tt(..,Et..))`, runtime `T.` -> `E.` |
| 195 `B90-154-standin-classes-yield` | anchor ok, body name stale | `Z.nativeClasses` -> `U.nativeClasses` |
| 023 `S1-023-remap-scan-indexof` (optional speed recipe) | its anchor (the hr() chain) no longer exists | **beta.93 does the job**: #160/#163 scan with a WebAssembly trie; entry stays optional and reports `skip` |
| 110 `S3-110-mixin-reuse-parent-configs` | anchor gone | **beta.93 does the job** (#163 `function Ue`: parent config reused only when it has no mixin lists and a pure or no plugin, recursively). Removed from the set; original kept in `B\superseded-by-b93\` |

Extra care items: per-page start counter A13 192 applies (fuzzy, `ln`->`sn`, `ys`->`zs`); OneConfig frame hook (P90-4 port, `web263RenderFrame`)
unchanged class, applies; C2ME builder/preparer: builder target count 1 (above), preparer + recipe 101 apply; Polydium ports: all 583+ entries load,
LevelRenderer targets unchanged.

## 4. Ports

`B\ports` = B7's 9 folders + two new ones, loaded first, then `B90 p1\ports\*`, then `P90-4`:
- `03-c10`: `C10-Polydium-GlSubData.json` (from `webcraft-C\ports-c10-b90`), placed **before** `50-c6-final`, so it replaces C6's GlSubData entry
  (count unchanged). Plain class (no mixin); its calls (`RenderSystem.getDevice`, `GpuDevice.createCommandEncoder`, `CommandEncoder.writeToBuffer`,
  `GpuBuffer.slice`, `GpuBufferSlice.map`) are in classes unchanged in beta.93.
- `04-c9`: C9's 14 entries (13 C2ME worldgen mixins + `C9-C2ME-dfc-NoiseRouterExtension`) from `webcraft-C\ports-c9-b90`; C9 reports 0 missing
  targets on beta.93; their only changed target class is `NoiseBasedChunkGenerator` (signatures identical). Row 13 uses W3's natives recipe (in the set).
- No port of b90-7 needed a rebuild: no target class changed members, and the 4 changed bodies keep the injection points checked above.

## 5. Static check results

| check | b93-1 | b93-1-lithium |
|---|---|---|
| reapply | rc 0, `ports 618`, `recipes 148` | rc 0, `ports 618`, `recipes 149` |
| recipe entries ok / FAIL / skip | 147 / 0 / 1 (S1-023, superseded) | 148 / 0 / 1 |
| syntax check | `ok 9 scripts` | `ok 9 scripts` |
| portcheck `B\ports` (all LO1/P6/C8/C9/C10/R010 entries) | 195 entries, 0 no match | same ports |
| ctxmap (stale names around anchors) | only artifacts left (regex flag `g`, local `l`, and the names I changed reported in reverse) | same |

Port count: b90-7 604 + 14 C9 = 618 (C10 replaces C6's GlSubData). Recipe count: b90-7 148 - S3-110 + 1 (classload split) = 148.

**Not run / risks:** no browser run, so nothing proves start-up, the new class-scan hook placement (`tt` is only called for jars with remap flags,
as Ie/Xe were), or the sky/worldgen fixes. Minified-name staleness inside recipes was checked by `ctxmap.py` (token alignment around each anchor),
which can miss a name used far from its anchor. Webcraft's new bounded reload guard (#162) and A15/A13's counters now both apply; their interplay is
untested. b90-7 / b90-5 stay as fallbacks.
