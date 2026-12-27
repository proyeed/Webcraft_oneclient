# B93-2: preview b93-2 = b93-1 + C11 (C2ME density-function layer) + C12 (C2ME natives-math) (item it_431a7cd8)

Written 2026-12-27 about 9:40 AM PST. `B` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B93-2`, `B8` = `...\handover\B8-b93`.
**Static checks only. b93-2 has not run in a browser** (JJ is online and tests himself). b93-1 and all earlier files are untouched.

## Files

| file | bytes | sha256 |
|---|---|---|
| `C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b93-2.html` | 134,964,287 | `14CB685E7A8E141AEA8AF9B036D3ECC0EC2D480EB2DECC93645057B7D9EC8A17` |
| `C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b93-2-lithium.html` | 134,965,631 | `48B9642CD31154056A53C15E530B8FC353A04A342F4D6789A44535596203BB11` |
| `C:\Users\JJ\Desktop\Webcraft\v31-preview-b93-2-WHAT-TO-TEST.txt` | ~19 KB | FIRST CHECK: join `localhost:25599` via relay `ws://127.0.0.1:8765/socket/`, ground or sky; step 6 fly/walk out 2-3 min into new land (new chunks, holes, stripes, freeze), Nether/End; step 7 the same in a NEW singleplayer world (on the server the server makes the land, so C2ME's client-side world-gen code only runs in singleplayer); then b93-1's checklist |

Build copies + logs: `B\p2\` and `B\p2L\` (`build.log`). Build: `python B\tools\build93_2.py <recipedir> <out>` (= B8's build8.py with port root `B\ports`, stock `B8\build\stock-b93-ota.html`).

## What went in

- Base: B8's b93-1 inputs (`B8\recipes`, `B8\recipesL`, `B8\ports`), copied to `B\recipes`, `B\recipesL`, `B\ports`.
- **C12** (`handover\C12-c2me-natives\HANDOVER.md`, "Apply order"):
  - recipe `40__U1-090-W3-java-lang-foreign.json` **replaced** by `C12\recipes\40__U1-091-C12-W3-java-lang-foreign-263.json` (same 3 entries/ids/anchors, only the embedded wasm changes: new 167,221-byte natives wasm with the 3 new 26.3 float kernels). Never both.
  - ports `webcraft-C\ports-c12\` (7 entries: Bindings, BindingsTemplate, TrackingVH, ISimplexNoiseSampler, natives MixinDoublePerlinNoiseSampler, MixinInterpolatedNoiseSampler, MixinDFTypesEndIslands) as `B\ports\03b-c12` (sorts **before** `04-c9`).
- **C11** (`handover\C11-c2me-dfc\HANDOVER.md`, "Order to apply"): ports `webcraft-C\ports-c11\` (19 entries: 16 dfc/base mixins incl. `MixinChunkNoiseSampler`, plus ducks `IFastCacheLike`, `ICompiledCachingAwareVisitor`, `DelegatingBlendingCachingAwareVisitor`) as `B\ports\05-c11`. No recipe.
- C9's 14 entries stay in `B\ports\04-c9` unchanged.
- The unregistered C2ME class named by C11 (natives `lithostitched.MixinFastNoiseConfig`, listed in no C2ME mixin json) and C12's unregistered list stay as C2ME ships them: not touched.

## Clash check (`B\tools\clash.py`)

1. **Same original class** across all of `B\ports`, `B90 p1\ports`, `P90-4`: only `C12-C2ME-ISimplexNoiseSampler.json` and `C9-C2ME-ISimplexNoiseSampler.json`.
   Resolved as C12 says: `03b-c12` loads before `04-c9`, so C12's entry wins. Nothing is lost: C12's class is C9's `perms` accessor **plus** the `offsetX/Y/Z`
   accessors (26.3 SimplexNoise adds its offsets). C9's file stays in its folder (inactive, first entry per original wins).
2. **Same mixin target + same member** among the C9/C11/C12 mixins (javap of every ported class: `@Mixin` targets, each Overwrite/Accessor/Invoker by member,
   each injector by method selector; 47 annotated members): only `GradientNoise.getPermutation()` accessor, in C12's ISimplexNoiseSampler and C11's
   IPerlinNoiseSampler (C9's copy is the superseded one). Same name, same descriptor `()[B`, same field `perms`: Sponge Mixin's accessor applicator
   merges identical accessors (C11 HANDOVER row 16), so both interfaces get the same generated method. No two mixins overwrite or inject the same member:
   C11 `eq-MixinDFTEndIslands` (equals/hashCode overwrite) and C12 `MixinDFTypesEndIslands` (ctor RETURN + sampleValue) share `EndIslandFunction$Sampler`
   on different members; C11 `MixinChunkNoiseSampler` and C9 `IChunkNoiseSampler` share `NoiseChunk` (injectors vs accessors).
   No port was dropped or changed.

## Counts

| | b93-1 | b93-2 | b93-2-lithium |
|---|---|---|---|
| ports | 618 | **643** (618 + 7 C12 - 1 superseded C9 ISimplex + 19 C11) | 643 |
| recipes | 148 | **148** (one file replaced) | 149 |

## Static check results

| check | b93-2 | b93-2-lithium |
|---|---|---|
| reapply build | rc 0 | rc 0 |
| recipe entries ok / FAIL / skip | 147 / 0 / 1 (`S1-023`, superseded by beta.93, as in b93-1) | 148 / 0 / 1 |
| C12 recipe | `W3-java-lang-foreign` fuzzy x1 (`T`->`E`, `jc`->`Nc`), both varhandle entries exact x1 | same |
| syntax check (node --check of all 9 scripts) | `ok 9 scripts` | `ok 9 scripts` |
| portcheck `03b-c12`, `05-c11` | 26 entries, 0 no match (every original = a class in the C2ME jars) | same ports |
| C11 `StrictCheck` (its tool, `C11\tools\StrictCheck.class`) on beta.93 engine classes over the 39 winning C9/C11/C12 classes (`B\chk\cls`, `B\chk\strictcheck-b93-2.txt`) | 54 OK; all C9 and C11 classes OK; 7 FAIL lines, all C12 classes | |

About the 7 C12 FAIL lines in C11's StrictCheck: C12 checks its own classes with `C12\tools\C12Check.java` (`C12\check-b93.txt`: every target resolves,
`missing total 0`, incl. `inject <init>(Lnet/.../SimplexNoise;)V` on `EndIslandFunction$Sampler`, which exists in beta.93's class: javap shows
`EndIslandFunction$Sampler(SimplexNoise)`). C11's tool reports interface/inherited calls (`Noise.get(DDD)F`, `NoiseStack$Layer.*`) and the ctor RETURN
injector as missing; and for `BindingsTemplate` it lists 26.2 members (`ImprovedNoise.xo/yo/zo`, `PerlinNoise.getOctaveNoise`) that are in C2ME's
**original, kept** class bytes (C12 appended the 26.3 templates and left the 26.2 ones as C2ME ships them). Those 26.2 templates are only reached by
C2ME's 26.2 code paths, which the ported mixins no longer call. Listed as a risk below, not changed (C12 owns those classes).

## Not run / untested

- No browser run: nothing proves Webcraft's mixin loader applies the 26 new entries, that world generation still produces correct terrain, or that the
  new natives wasm loads through the java.lang.foreign recipe in a page. C11/C12 ran their own bit-exact tests outside the browser.
- In a first run's log, the left-out lines for the C2ME dfc/natives mixins should be gone and no new left-out/Pruned lines appear.
- On the test server, chunks are generated by the server, so C2ME's world-gen code only runs in a singleplayer world (WHAT-TO-TEST step 7).
- Risk: C12's `BindingsTemplate` still names removed 26.2 members in its kept 26.2 methods; harmless unless something calls those methods.
- Risk: the duplicate `getPermutation` accessor relies on Sponge's merge of identical accessors.
