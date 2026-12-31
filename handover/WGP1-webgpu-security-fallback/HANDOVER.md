# WGP1: "WebGpuBackend.createWindow is not for mods" kept JJ's tab on WebGL2 (item it_39c0417d)

`W` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\WGP1-webgpu-security-fallback`, `H` = `...\webcraft-goal\handover`.
Nothing was written to the Desktop. No other hand-over was edited (test tools are copies in `W\tools`).

## 1. Cause

JJ's log (`C:\Users\JJ\.kiro\crew\uploads\e8f6e958ca634657921ebbdfc7fdd2a3_webcraft-console-webcraft-v31-preview-b93-36s-lithium-20261228-1436-now.log`, line 955):
```
39.160 I [26.3-web] graphics: WebGL2 - WebGL2 forced after a WebGPU failure earlier in this tab (construction failed: java.lang.SecurityException: com/mojang/blaze3d/webgpu/WebGpuBackend.createWindow is not for mods)
```
That load never tried WebGPU itself: it read a mark that an EARLIER load in the same tab had written. The chain:

1. **The mod.** JJ's pack has `cwb-5.0.1+26.3.jar` (Cubes Without Borders). His log names 147 jars, and 26 of them are newer 26.3 builds than the ones in the test pack (`W\tools\jardiff.py`). Line 171 of its `WindowMixin` (sources jar, downloaded from Modrinth to `W\inputs`) has
   `@ModifyArg(method = "createWindow", at = @At(value = "INVOKE", target = "Lcom/mojang/renderpearl/api/device/GpuBackend;createWindow(Ljava/lang/String;IIJ)J"), index = 3, require = 0)`.
   The test pack has `cwb-5.0.0+26.2.jar` instead. Its mixin targets 26.2's GLFW call, so `Window.createWindow` stays native. That is why T25, T29, T36 and WGP1's own r1 never saw the error. r1 used the 141-jar test pack, cold and after F5, on b93-36s-lithium (`W\logs\r1.console.log`): all 4 loads reported `graphics: WebGPU` and none threw the SecurityException.
2. **Translated Mojang bytecode.** A mod changed Mojang's private `Window.createWindow(GpuBackend,int,int,String)J`, so it runs as translated bytecode. javap of `H\B8-b93\eng93\engine-classes\com\mojang\blaze3d\platform\Window.class` (`W\logs\javap-Window.txt`) shows `invokeinterface GpuBackend.createWindow:(Ljava/lang/String;IIJ)J` at offset 13, and `Window.<init>` calls the method at offset 198. The receiver is Webcraft's `com.mojang.blaze3d.webgpu.WebGpuBackend`.
3. **The guard.** The translator resolves that interface call to the receiver's own class. Lines 164-165 of `scripts/mod_engine/engine.txt` put `WebGpuBackend` in the table with `only ... live`, so its `createWindow` row exists with bit 1 (callable) clear. `compile()` then returns `blocked(...)`. The readable source is `H\ENG1-engine-patch-stage\src\target_teavm_263\wasm-gc\minecraft-web-jvm-translator.js` line 81457. In b93-36s the minified `jvm:js_translator.js` has it at offset 16411819: `if(0==(1&a))return 0!=(l.accessFlags&Yo)||"<clinit>"===l.name?null:en(i.name+"."+l.name);`, where `en` throws `SecurityException(what+" is not for mods")`. So Mojang's own call was refused as if a mod had called a method meant only for Webcraft. With WebGL2 the receiver is `GlBackend`, which `engine.txt` line 109 leaves out of the table entirely. The same call then goes through the `GpuBackend` interface entry and works, so WebGPU was the only backend hit.
4. **The fallback to WebGL2.** `WebMain` catches the exception during construction (`WebMain.java` lines 318-323: `construction failed` -> `graphicsConstructionFailure` -> `WebGpuBackend.reloadWithWebGl("construction failed: " + e)`). `WebGpuBackend.markWebGlFallback` (`WebGpuBackend.java` lines 211-229) then writes the reason to `sessionStorage["minecraft-web.webgpuFailed"]` and reloads the page.
5. **The mark never clears.** `overrideJs()` and `wanted()` (`WebGpuBackend.java` lines 196-202 and 42-46) choose WebGL2 for every later load while that key exists. Nothing ever removes it, and sessionStorage lasts as long as the tab, through F5 and through pages of other builds. Once b93-36s failed, every later page in that tab started on WebGL2 with the reason "WebGL2 forced after a WebGPU failure earlier in this tab (...)".

RLD1 (396), BLK2 (790) and the CMP cache recipes are not involved. The call stack is Mojang `Window.<init>` -> `Window.createWindow` (changed by CWB) -> `GpuBackend.createWindow`.

## 2. Fix: recipe 800

The recipe is `W\recipes\800-WGP1-webgpu-security-fallback.json`, with 2 entries, written by `W\tools\mkrecipe.py`.

**Entry 1, `WGP1-800-interface-dispatch`, target `jvm:js_translator.js`** (the anchor quoted above, which matches once). Some table methods have bit 1 (callable) clear but still implement an abstract method that mods may call. When such a method meets all of these conditions, the translator now returns that abstract entry instead of refusing:
- it is an instance method (not private, not static);
- it implements an ABSTRACT method declared by a superclass or interface outside Webcraft's own packages;
- that abstract method's row is callable.

EngineWeaver emits abstract entries as `INVOKEINTERFACE`/`INVOKEVIRTUAL` (`EngineWeaver.java` lines 1846-1849), so the engine dispatches to the object's own native method. That matches Java's rules for Mojang's `GpuBackend.createWindow` call, and it is what the GlBackend path already does. The translator logs it once per method: `[WGP1] com/mojang/blaze3d/webgpu/WebGpuBackend.createWindow(...)J runs through com/mojang/renderpearl/api/device/GpuBackend's callable abstract entry ...`.

The guard still refuses mods everywhere else:
- direct calls to Webcraft-only methods such as `WebGpuBackend.reloadWithWebGl`;
- static and private methods;
- overrides of concrete Mojang methods;
- anything reachable only through an interface in Webcraft's own packages (`net/minecraft/client/web/`, `com/mojang/blaze3d/webgpu/`, `org/lwjgl/`), so the auth vault's classes stay closed.

The only new reach is what the Mojang or JDK interface already exposes on that object.

**Entry 2, `WGP1-800-webgpu-mark-per-build`, target `inline:webcraft-auth-vault-v1`.** The block is `W\src\wgp1-flag.js`, placed just before BLK2's 790 block (anchor matches once). It ties the mark to the page build that wrote it:
- On `pagehide`, a mark with no owner gets one: `sessionStorage["webcraft.wgp1.webgpuFailedBy"]` = `location.pathname|document.lastModified`.
- At the start of the next load, if the mark belongs to a different page build, or has no owner (written by a page from before WGP1, as in JJ's tab), it is removed before the engine reads it. The Console then shows `[WGP1] removed the WebGPU-failed mark of an earlier page build ...`.
- A mark written by the same page build stays (`[WGP1] ... kept`). A real GPU failure therefore still keeps WebGL2 after F5, as the engine was designed, and the page cannot get into a reload loop.

Nothing is forced: the engine's own `wanted()` and `claimCanvas()` still decide.

## 3. Build (offline)

`W\tools\split-wgp1.py` is B36S's `split-b36.py` with `W\recipes` added as the LAST recipe dir. It writes `W\build\...-b93-37-wgp1...` with tag `B93-37-WGP1`. Logs are `W\logs\build-lithium.log` and `build-plain.log`.

| page | sha256 | ok/FAIL/skip | cache tag |
|---|---|---|---|
| `W\build\webcraft-v31-preview-b93-37-wgp1-lithium.html` | `A116597A88C4E8E851305E0DB2AA225CA586166D40B1D4E914823120038C2DEE` | 363/0/1 (the skip is S1-023, as before) | `wc-5a7d87e58c` (b93-36s: `wc-e2dffaff55`) |
| `W\build\webcraft-v31-preview-b93-37-wgp1.html` | `7B03FDF16CC639C4E0B42A973CC59F7E5A3410E9BE1AB89EFBA4127DEF877E4D` | 363/0/1 | `wc-52f41d4089` (b93-36s: `wc-c59a2ec6b6`) |

Page diff against b93-36s (`W\tools\diff37.py`, output in `W\logs\diff37-lithium.txt` and `diff37-plain.txt`). Only two things changed:
- inline script 0, which equals the old script plus entry 2, byte for byte;
- jvm member `js_translator`, which equals the old one plus entry 1 once the cache tag is normalised.

No js_all member, boot slot or other chunk changed. The cache tag changes because entry 1 is a keyed translator recipe, so the first load of b93-37 compiles from cold.

## 4. Offline checks

- node --check (KiroCrew.exe with `ELECTRON_RUN_AS_NODE=1`) passed with exit 0 on the patched translator, inline script 0 and the flag block. The control file `src\pre\bad.js` exited 1. `W\tools\precheck.py` applies both entries to the b93-36s dumps, and each anchor matches exactly once.
- `W\tools\t800.js --mutants` (output in `W\logs\t800.txt`) runs entry 1's exact replacement text against a model engine table, and entry 2 against a model sessionStorage. The model table holds GpuBackend, WebGpuBackend, a Webcraft interface with a vault class, and a concrete Mojang class. Result: **14 pass, 0 fail**.
- The same harness caught 5 of 6 mutants. The one it missed drops the `bits&1` test on the abstract row, and it behaves the same as the real code: `stub()` already returns null for a row that is not callable, and the code then refuses.

## 5. Browser proof

All runs used one headed real-GPU test Chrome with its own profile `W\prof-<tag>`, deleted before and after the run, never JJ's Chrome. No site data was cleared in any real profile. The run started only when no other `browser*.lock` was held and at least 7 GB was free; `W\tools\gate.ps1` and the WGP1 copy of `locked.py` take a slot only while no other browser lock is held. Playwright `console` and CDP `Log.entryAdded` were captured in full to `W\logs\<tag>.console.log`. Per-load summaries come from `W\tools\count2.py` (`W\logs\r1.summary.txt`, `r2.summary.txt`). Proof stops at the first menu, where readiness = a PolyPlus screen with no overlay (`tools\probe-ready.js`). The PolyPlus lobby scene currently fails in test profiles on b93-33s through b93-36s ("Scene bundled did not load ... Function.apply is null", owned by NET5), so per the conductor the menu drawing on WebGPU counts as enough here.

**r1** (3:06-3:36 PM, 141-jar test pack with cwb-5.0.0+26.2): b93-36s-lithium cold, then F5 (warm), then same tab -> b93-37-wgp1-lithium, then F5. All 4 loads: `graphics: WebGPU - WebGPU adapter and device ready (nvidia|WebGPU|blackwell)`, 0 SecurityException. With the old CWB, b93-36s does not reproduce.

**r2** (3:59-4:11 PM, `W\logs\r2.console.log`, `r2.stdout`; mods = the 139 test jars without cwb-5.0.0, plus the FRZ1 stand-ins jar, plus `W\inputs\cwb-5.0.1+26.3.jar` from Modrinth, sha1 `89051995B7EE6D6F6868B9DD1456C8B554198679`, the version in JJ's log). One tab, in this order:

| load | page | what the Console says |
|---|---|---|
| A (cold) | b93-36s-lithium | 40.7 s `graphics: WebGPU - ... ready`; 53.5 s `construction failed: ... WebGpuBackend.createWindow is not for mods`; 53.5 s `graphics: WebGPU failed after start (construction failed: java.lang.SecurityException: com/mojang/blaze3d/webgpu/WebGpuBackend.createWindow is not for mods); reloading with WebGL2` |
| A' (engine's own reload) | b93-36s-lithium | 81.5 s `graphics: WebGL2 - WebGL2 forced after a WebGPU failure earlier in this tab (construction failed: java.lang.SecurityException: com/mojang/blaze3d/webgpu/WebGpuBackend.createWindow is not for mods)`, **the same line as JJ's log**. B93-19 backend WebGL2. sessionStorage mark = that reason, owner null (EVAL at 194.8 s) |
| B1 (same tab, mark still set) | b93-37-wgp1-lithium, cold (new cache tag) | 213.6 s `[WGP1] removed the WebGPU-failed mark of an earlier page build in this tab (written before WGP1; ...); this load tries WebGPU`; 248.4 s `graphics: WebGPU - ... ready`; 259.2 s `[WGP1] com/mojang/blaze3d/webgpu/WebGpuBackend.createWindow(Ljava/lang/String;IIJ)J runs through com/mojang/renderpearl/api/device/GpuBackend's callable abstract entry ...`; no construction failure; B93-19 backend WebGPU, 8 frames submitted; menu (PolyPlus onboarding over the 3D scene) at 351 s, `shots\r2-B1.png` |
| B2 (F5) | b93-37-wgp1-lithium, warm | 396.9 s `graphics: WebGPU`; [WGP1] dispatch line; 0 `is not for mods`; B93-19 WebGPU, 18 frames; menu at 500.6 s, `shots\r2-B2.png` |
| C1 | b93-37-wgp1 (plain), cold | 556.1 s `graphics: WebGPU`; [WGP1] dispatch line; 0 `is not for mods`; B93-19 WebGPU, 8 frames; menu at 665.7 s, `shots\r2-C1.png` |

In the whole of r2, the only `is not for mods` text after load A' is inside B1's `[WGP1] removed ...` line, which quotes the old mark's reason. No SecurityException was thrown by b93-37-wgp1. EVAL after B1, B2 and C1: mark null, `__wgp1Up` = `["com/mojang/blaze3d/webgpu/WebGpuBackend.createWindow(Ljava/lang/String;IIJ)J"]`, so only that one method took the new branch.

Not run in a browser: the "same build keeps its own mark" case (a real GPU failure on b93-37). Only the harness covers it (section 4).

## 6. Fold in

Add `H\WGP1-webgpu-security-fallback\recipes` as a recipe dir after B36S's `inputs\r790`, for both pages, as line 44 of `W\tools\split-wgp1.py` does. Entry 2 anchors on BLK2's 790 comment `/* BLK2 black-screen message (recipe 790).`. On a build line without 790, move that anchor to the CR1 comment `/* CR1 crash-safe Console log (recipe 370).`. Expect 2 more ok lines (363 in total) and a new cache tag. Copying to the Desktop and updating the checklist are the conductor's call and were not done here.

## 7. Limits, not checked

- `engine.txt` is unchanged because there was no engine build. The fix lives in the translator, so a future engine that exports `WebGpuBackend.createWindow` would simply never reach the new branch.
- The mark's owner is the page path plus the file date. Re-copying the same page file gives it a new date, so that tab tries WebGPU once more. If the page crashes before `pagehide`, the mark has no owner, and the same page tries WebGPU once more on the next load.
- Other Webcraft classes kept with `only` (for example ShaderPacks) are affected only where they implement a callable abstract Mojang or JDK method. I did not check them one by one.
- The mark logic runs inside the auth-vault inline script, before the vault wraps Storage, and it reads and writes only the two keys named above.
- The test pack still differs from JJ's in 25 other jars (newer 26.3 builds). Only CWB was swapped in for the proof.
