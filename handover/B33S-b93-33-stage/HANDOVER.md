# B33S: b93-33 stage build = b93-32 + every page-side fix accepted since (item it_66ef47ff)

Written 2026-12-28, about 12:45 PM PST. `D` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B33S-b93-33-stage`, `H` = `...\webcraft-goal\handover`.

**Check build only, NOT delivered.** Nothing was copied to the Desktop (the build sets `SRC3_OUT` to `D\build`). It ships only after JJ has tested b93-32.
Offline only, because JJ is online. No browser, CDP, test Chrome, InitTest or engine build was run. The ENG1 engine patch is not included.
No recipe or port file was edited. Every input is a byte copy of its hand-over's file, sha256 checked (`D\logs\inputs-sha256.txt`). No mixin or fix was dropped, switched off or skipped. No recipe conflict came up, so no anchor needed porting.

## 1. Fold-in table

The base is B32's exact b93-32 line (`H\B32-b93-32-build\tools\build.ps1`), with the same stock (`SRC3-b93-source-190\build\stock-b93-190-hybrid.html`) and the same builder chain (`build22.py` -> `build93_11s.py` -> `reapply.py`). Recipe dirs come after `B32\r600b` in the order below. Within a dir, files are sorted by name.

| order | fix | source hand-over | file in `D` (copied byte for byte) | sha256 | order rule from the hand-over |
|---|---|---|---|---|---|
| R1 | first-resource-load fix (hooked-method listener lookup) | `H\S32-resource-pass1` | `r620\620-S32-hook-listener-gen.json` | `D5BA054572654455B05F69C349BDBCE2B204A46456AE5227167768930811FCF2` | none |
| R2 | FB4 recipe 625 (ModelManager dormant rule) | `H\FB4-modelmanager-port` | `r625\625-FB4-dormant-web263reload.json` | `E1E568D20E501AAF75847E2606220EFE7F08EC4EBF211F152D8DD8471D3CB3F9` | after r600b; must ship with FB4's port (P5) |
| R3 | mod-setup fix (String.replace(char,char) memo) | `H\S33-mixin-setup` | `r633\633-S33-string-replace-cc-memo.json` | `055CE5669DFE25DF470932245017841ACE87A4B674D2AA4E8F48583719BAAE34` | none (633 last in S33's own build) |
| R4 | CMP1 nested-jar unpacker, 645 | `H\CMP1-startup-compile` | `r645\645-CMP1-inflate-wasm-cap.json` | `228A21CE37D298C1592E4B3C50B49D8270B98C9FEBD2BFCFE1784D739CF6929A` | before 646 |
| R5 | CMP1 nested-jar unpacker, 646 | `H\CMP1-startup-compile` | `r646\646-CMP1-inflate-big-entry.json` | `D02DD0E995A1F61B7AD7DB3D87AFF9C23FCF82DB3643C16EAAFFD5D8AE28EB7E` | after 645 (646b anchors on 645's text) |
| R6 | CMP2 recipe 650 (inert plugin callbacks) | `H\CMP2-warm-weave` | `r650\650-CMP2-inert-plugin-callbacks.json` | `8B08E7F34217777D70E7AC48938703D0687B651131CF10B2C57321078B02697D` | none |
| R7 | NET2 recipe 700 (URLConnection over browser net) | `H\NET2-polyplus-online` | `r700\700-NET2-urlconnection-browser-net.json` | `57065562E61895FC513D77628A4458112C5CCFB843FA437988E82ED750AB0784` | after r600b |
| R8 | HOOK2 recipe 710 (dormant hooks wake as on a PC) | `H\HOOK2-dormant-ports` | `r710\710-HOOK2-dormant-pc-wakes.json` | `CF0C35421FF5E8FF2A310AE791662B9D240672B1C0159AC1FD0CFD3C2BB0AABA` | after the 6xx/700 dirs |
| R9 | PX1 recipe 720 (translator) | `H\PX1-polyplus-proxy` | `r720\720-PX1-proxy-translator.json` | `F42FE8D0A9E124D16225413A880859EF3F798B1D7B34E02C4EB806481DD6C641` | last (after PP2 360/363, NET1 280) |
| R10 | PX1 recipe 721 (auth vault) | `H\PX1-polyplus-proxy` | `r721\721-PX1-proxy-vault.json` | `B8041022E2922B8FAEC95AE698264A446911D95A2E6C14ED1A256C51C328809F` | last |
| P1 | PX1 port entry (CIOEngine WebSocket) | `H\PX1-polyplus-proxy` | `ports\PX1\PX1-CIOEngine-websocket.json` | `DDC124AD7B9180BE5981F7937B0FA9F9C9B4361C14E864D20CC565C28C312959` | first in `B93_FIRST_PORTS`, before MIX2 (wins over NET1's CIOEngine entry) |
| P2 | FB2 page-side ports (Lithium, debugify, zfastnoise) | `H\FB2-server-fallback-ports` | `ports\FB2\FB2-ports.json` | `A271E843A0844F3F3E2BA7C3495CE37D960098B97D006AB8062ABDA40FC12320` | front of `B93_FIRST_PORTS`, before B90 p1 (wins over 70-W3's zfastnoise) |
| P3 | INJ1 ports (Fabric protocol-api, Architectury onBreak) | `H\INJ1-fabric-architectury` | `ports\INJ1\INJ1-ports.json` | `C4CD5A196E62C2713E132390369D6710E3C4A34F54A9BA35DEB4EF34BB533854` | in `B93_EXTRA_PORTS` |
| P4 | FB3 page-side ports (`ports` only) | `H\FB3-render-fallback-ports` | `ports\FB3\FB3-ports.json` | `8C1E2EE0C97FF67F489236BACBE999BC295F261F1CFF5B4B14B85800C8E57365` | in `B93_EXTRA_PORTS`; order free |
| P5 | FB4 port (ModelManagerMixin) | `H\FB4-modelmanager-port` | `ports\FB4\FB4-ports.json` | `D0902CCC9D9466A7F17A40F02F66CEA447153C581B11606A0F2AEC6DE509EAAA` | in `B93_EXTRA_PORTS`; with 625 |
| T1 | S35 weave-cache key (build tool) | `H\S35-cache-tag` | `tools\reapply.py`, `tools\weavetag.py`, `tools\guard.py`, `tools\weave-neutral.json` | `F74DC84938024655AF6C669C1C22CDDDFAC0EAEA04997F949E989784CFFF584F`, `57CBC104B59B9F68988CEF02F2B889A484F06C920F97DB247109B173E2C02829`, `EBB68BE8143F4D8BE77FC6F80BFD19B5CAB558C1E85568CDADE5E7C114337813`, `240156D0EB08F0B61B131092848D0E021960B71A892AE613EA03AAF5A0168A40` (equal to S35 section 2) | `REAPPLY_TAG_MODE=weave`, `REAPPLY_WEAVE_NEUTRAL` = that list |

Ports in `B93_FIRST_PORTS`: PX1, FB2, then MIX2 (as before). PX1 and FB2 touch different original classes, so the order between the two does not matter. Ports in `B93_EXTRA_PORTS`: P1-pruned, NET1 (as before), then INJ1, FB3, FB4.

Build tool changes. Each is a copy of SRC3's file, diffs recorded in its header line:
- `D\tools\build.ps1` is B32's script with the 10 recipe dirs added, tag `B93-33S`, and output to `D\build`.
- `D\tools\build22-b33s.py` is SRC3 `build22.py` with tag mode `weave` plus the neutral list, the port lists above, and a call to the copy below.
- `D\tools\build93_11s-b33s.py` is SRC3 `build93_11s.py` with only the reapply path changed to `D\tools\reapply.py`, which is S35's copy. This is S35 fold-in step 1, "point build93_11s.py's reapply path at S35's reapply.py".

**Left for the engine build (not included here; all staged in `H\ENG1-engine-patch-stage`):**
- FB2 port263 edits: LivingEntity, ServerLevel, ChunkMap.
- FB3 port263 EntityRenderDispatcher, together with FB3's page-side `ports-erd`. `ports-erd` was left out on purpose, because FB3 section 7 says never to ship it without the engine change: modernfix would hit a HashMap cast.
- FB5 WebMixin fix C, which needs the `p-engine-mixins` splice.
- S34 ModJarInspector.
- After the engine build, the next stage build adds `ports-erd` and sets `SRC3_STOCK` to ENG1's `stock-b93-eng1-hybrid.html`, as in ENG1 BUILD.md "Fold into the next preview".

INJ2 (Lithium Brain) was not in the fold-in list and has no recipe or port file, so it is not included.

## 2. Pages and counts

| | b93-33s-lithium | b93-33s (plain) |
|---|---|---|
| file | `D\build\webcraft-v31-preview-b93-33s-lithium.html` | `D\build\webcraft-v31-preview-b93-33s.html` |
| bytes | 134,797,281 | 134,797,281 |
| sha256 | `4ABCCDED3905C32E761CBB6E4C643843E1516FED4053C4F92E97333DFD16C3AA` | `8669B6FAD089AE62B66CDC67423312C4611325068EBD41833B668A2C5273AAFF` |
| recipes ok / FAIL / skip | **340 / 0 / 1** (b93-32: 310 / 0 / 1) | **340 / 0 / 1** (b93-32: 310 / 0 / 1) |
| new ok lines | 30: 620 a-e, 625, 633, 645, 646a/b, 650a/b, 700 a-e, 710 a-f, 720 a-c, 721 a-d, each `exact x1 renamed {}` | same 30 |
| only skip | `S1-023-remap-scan-indexof` (exact 0 / fuzzy 0, the known skip) | same |
| ports | 655 (b93-32: 646) | 655 |
| weave tag line | `weave tag: 292 of 341 recipes keyed, 14 neutral-listed left out` (S35 expects 14) | same |
| cache tag | `wc-c60a5cc986` (b93-32 `wc-e51dac118c`) | `wc-08db05d053` (b93-32 `wc-f2bf59f59a`) |
| syntax | `syntax check: ok 12 scripts` (b93-32: 11; the 12th is `js_simd_kernels`, which 646a now changes) | same |
| build | `D\logs\build-lithium.log`, exit 0, 54 s | `D\logs\build-plain.log`, exit 0, 54 s |

**Anchors matched 0 or more than 1 times:**
- 0 times: only `S1-023-remap-scan-indexof`, the known skip, the same as b93-32.
- 2 times: the same 10 multi-site recipes as b93-32 and b93-31 (`tr-arraylength-message`, `tr-bindgroup-window-shims`, `tr-legacy-getkey`, `tr-legacy-iskeydown`, `tr-server-jars`, `x2-member-ports`, `x3-member-ports`, `S7-210-load-note-hook`, `S10-215-countdown-hook`, `S11-290-hook`).
- Every one of the 30 new entries matched exactly once, with no fuzzy match and no rename. The set of fuzzy lines is identical to b93-32's (Compare-Object found no difference).

**Build log vs b93-32** (`D\tools\cmplog.py`, from B32; `D\logs\cmplog-lithium.txt`, `cmplog-plain.txt`): the only lines that are new are the 30 above, and no line exists only in the old log.

## 3. Static checks and diff vs b93-32

**Page diff** (`D\tools\pagediff-b33s.py`). This is B32's `pagediff.py` extended to js_all and inline targets and to the port table. Output is in `D\logs\pagediff-lithium.txt` and `pagediff-plain.txt`, and the result is the same on both pages:
- 15 chunks, same ids. Only `p-jvm` and `p-ppmd` differ, and the same two OTA hashes.
- Inline scripts: only #0, the auth vault (721), differs. jvm members: only `js_translator` differs (`js_bridge` byte-equal). js_all: only `js_simd_kernels` differs (646a).
- b93-32 plus the 30 recipe entries (each anchor x1, in build order) gives exactly b93-33s's vault, kernels, bridge and translator, once the cache tag and the port table are normalised. All four compare `True`.
- Port table: 646 -> 655, GPU relocations unchanged.
  - **Added (9):** FB2 Lithium `no_air_counting.ServerLevelMixin` and debugify `ChunkMapMixin`; INJ1 Fabric protocol-api and Architectury `MixinServerPlayerGameMode`; FB3 Fabric `SectionCompilerMixin`, ModernFix `RebuildTaskMixin`, Particle Core `ParticleGroupCountMixin` and Polydium `MixinAnimateTickFluid`; FB4 `ModelManagerMixin`.
  - **Replaced (2), as the hand-overs require:** NET1 CIOEngine -> PX1 CIOEngine, and 70-W3 zfastnoise -> FB2 zfastnoise.
  - **Removed:** none.
- So the only changes against b93-32 are the listed fixes plus the S35 cache tag.

**node --check** (KiroCrew.exe with `ELECTRON_RUN_AS_NODE=1`, on the dumped translator, bridge, kernels and vault in `D\src\b33L` and `D\src\b33P`): exit 0 on all 8 files (`D\logs\nodecheck.txt`). The builder's own syntax check also passed (`syntax check: ok 12 scripts`).

**HOOK2 step 4** (`H\HOOK2-dormant-ports\tools\h710.mjs <translator> --mutants`, `D\logs\h710.txt`): on both pages it printed `9 pass, 0 fail` and all 8 mutants were `CAUGHT`.

## 4. Checklist

`D\v31-preview-b93-33-WHAT-TO-TEST-draft.txt` (draft) adds:
- the loading-screen countdown;
- F5 timing;
- Settings after F5;
- joining localhost:25599;
- setting the PolyPlus proxy address with `#px1=...`, including the Console lines `[PX1]`, `[CMP1]`, `[S32]`, `[S33]`, `[CMP2]` and `[net] NET2`.

## 5. Not checked, risks

- No browser run (JJ online), so there are no start time, Console, F5, join or FPS numbers for this build.
- S30's risk carries over: 600b's speed is a V8 JIT effect that depends on the translator text, and 620/633/645/650/700/710/720 all change the translator. 600b should be re-timed offline (S30 harness) or in the browser before b93-33 ships.
- S35's cache tag means the first start of b93-33 weaves cold, which is expected for any jvm recipe change. CMP2's warm-start saving shows from the second start onward.
- Each hand-over's own harness proofs (FB2/FB3/FB4/INJ1/CMP1/CMP2/S32/S33 equality runs) were not rerun on these pages. Only HOOK2's step-4 suite was rerun. Their recipes applied byte-for-byte with anchors x1, and the port entries are byte copies.
- PX1 only has an effect after JJ deploys the Worker (`H\PX1-polyplus-proxy\SETUP.md`).
- `D\src\b33L` and `D\src\b33P` (about 20 MB each) are kept for harness reruns.

## 6. Reproduce

```
cd D\tools
powershell -File build.ps1 -kind lithium ; powershell -File build.ps1 -kind plain
python cmplog.py ..\logs\build-lithium.log H\B32-b93-32-build\logs\build-lithium.log
python pagediff-b33s.py <b93-32 page> <b93-33s page> ..\src\b33L|b33P <D\r6*\*.json, D\r7*\*.json sorted by name>
$env:ELECTRON_RUN_AS_NODE='1'; & 'C:\Program Files\KiroCrew\KiroCrew.exe' --check ..\src\b33L\jvm_js_translator.js
```
