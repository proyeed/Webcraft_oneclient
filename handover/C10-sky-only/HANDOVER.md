# C10: why 140-jar worlds on beta.90 draw sky only (item it_d7bed95f) - hand-over

Written 2026-12-27, 07:55-08:20 AM PST. Static work only: no browser, no Chrome, no preview build. `C10` = this folder,
`WC` = `C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-C`, `LOGS` = `WC\logs`, `ENG90` =
`handover\LO1-leftout-mixins\eng90\engine-classes` (beta.90 engine classes, `port\` = Webcraft's port classes).

## 1. Result in one paragraph

The sky-only frame follows **Polydium**, not OverflowAnimations, OBE, particle_core or sciophobia. C8 counted Polydium
as cleared by the fogB run, but **Polydium's code never ran in fogB**: that log has 0 `Applied source compatibility
port: Polydium` lines and 0 `mixins.polydium.json` lines (only its assets were extracted; why it did not start there is not
established: its `fabric.mod.json` depends on `oneconfigv1 >=1.7.1` and fabric-language-kotlin, both in fogB). Polydium's code runs only in the sets that show sky only. In exactly those sets, the
Console has 248-252 `WebGL: INVALID_OPERATION: bufferSubData: no buffer` warnings, which start right after Polydium's
`GlSubData` port line, until Chrome's "too many errors" cap stops reporting them (still in the lobby, before the world).
`GlSubData.write` is the upload path for Polydium's **level projection ring** (`MixinLevelProjectionRing` replaces
`ProjectionMatrixBuffer.writeBuffer` for `GameRenderer.levelProjectionMatrixBuffer` and writes the 64-byte projection
matrix through `UniformRing.write` -> `GlSubData.write`), the global-settings ring and the DynamicGpuData staged writes.
When those writes fail, the world projection UBO the terrain shaders read is never filled, so no world geometry reaches
the screen: what is left is the target's clear colour, which is the fog/sky colour (black at night, blue by day). The
HUD, hand and F3 use other projection buffers and still draw. That is the reported picture: meshes built (32-40
renderable sections, 77 meshes), frame sky only. The fix is a real port of `GlSubData.write` (section 3).

## 2. Evidence

### 2a. Log table (all from C8's runs on b90c8t, M1 server, full Console logs)
| log (`LOGS\`) | frame | Polydium ports applied | `mixins.polydium.json` lines | `bufferSubData: no buffer` |
|---|---|---|---|---|
| `C2-b90c8t-sub-fogA.log` | ground | 0 | 0 | 0 |
| `C2-b90c8t-sub-fogB-s2.log` (polydium jar in the set) | ground | **0** | **0** | 0 |
| `C2-b90c8t-sub-halfA.log` | did not join | 0 | 0 | 0 |
| `C2-b90c8t-sub-qB2.log` | did not join | 0 | 0 | 0 |
| `C2-b90c8t-sub-qC1.log` | did not join | 0 | 0 | 0 |
| `C2-b90c8t-sub-halfB.log` | **sky only** | 127 | 37 | 248 |
| `C2-b90c8t-sub-qB1.log` | **sky only** | 127 | 37 | 252 (+ cap line) |
| `C2-b90c8t-all.log` (140 jars) | **sky only** | 127 | 37 | 248 (+ cap line) |
Earlier 140-jar logs follow the same split: `C2-b90a-all.log`, `C2-b90c8r-all.log`, `C2-b90c8s-all.log` 248 each; every
c2me/perf/vmp/lux subset 0. (Logs from before 00:53, e.g. diag-c8c/e/f, show 0 because the driver filtered the Console then.)
Counts made with `Select-String` over the logs; line diff of the Polydium lines fogB vs qB1: `C10\tools\logdiff.py`.

### 2b. Where the failing writes come from (qB1, lines 1250-1253)
`... Polydium: GlSubData uploads through the 26.3 DirectStateAccess$Emulated sequence (bind to selectBufferBindTarget,
glBufferSubData, unbind) when Webcraft does not expose GlBuffer$Direct.dsa` is followed at once by the first
`bufferSubData: no buffer`. E7 measured the failing writes earlier (`handover\E7-kept-meshes\HANDOVER.md` section 4,
run E7-k12): all on `UNIFORM_BUFFER`, offset 0, 48 or 64 bytes, from two buffers in pairs, 354 of 4953 bufferSubData
calls. 64 bytes is `RenderSystem.PROJECTION_MATRIX_UBO_SIZE` (one mat4). E7 left the cause open ("bind left no WebGL
buffer on UNIFORM_BUFFER").

### 2c. Code path (javap of the classes b90-6 loads; `C10\tools\eff.py` rebuilds b90-6's first-wins port order and
dumps the effective classes to `C10\work\eff\<jar>\`)
- `polydium: mixin/client/perf/MixinLevelProjectionRing` (D's v29 port, `000-v29-ports-nopolydium.json`):
  `@Inject(method="writeBuffer", at=HEAD, cancellable)` on `ProjectionMatrixBuffer`. When the buffer is
  `GameRenderer.levelProjectionMatrixBuffer` (accessor `MixinLevelProjectionRingOwner`), it creates
  `MappableRingBuffer(name, usage 130 = UNIFORM|MAP_WRITE, PROJECTION_MATRIX_UBO_SIZE)`, builds the Std140 mat4 and
  returns `UniformRing.write(ring, data).slice()` instead of the vanilla buffer (insns 61-119).
- `polydium: client/perf/UniformRing.write` (C6 relocated): `ring.rotate(); buf = ring.currentBuffer();` if `buf`
  is `GlBuffer$Direct` and `PersistentRingBuffer.persistentData` gives a view -> copy; else if
  `GlSubData.applies(buf)` -> `GlSubData.write(buf, 0, data)`; else map(false, true) and copy (insns 0-127).
  Webcraft reports no persistent mapping (`[mod:polydium/perf] StagedPoolMappable: device persistentMapping=false`), so
  the GlSubData branch is taken.
- `polydium: client/perf/GlSubData.write` (C2's port, `50-c6-final\C6-C-entries.final-0416.json`): `dsa` from the
  accessor is null in Webcraft, so it runs `GlStateManager._glBindBuffer(selectBufferBindTarget(usage), gl.handle());
  _glBufferSubData(...); _glBindBuffer(target, 0)` from mod code.
- Webcraft's GL layer (`webcraft-b88-src\game263-teavm\src\main\java\com\mojang\renderpearl\backend\opengl\GlApi.java`,
  same in beta.90's engine): `glBindBuffer` (line 1304) binds `buffers.get(buffer)` and tracks the binding per target;
  `glBufferSubData` (line 1445) writes to the tracked buffer. "no buffer" therefore means the handle the mod passed does
  not name a live WebGL buffer (the binding is tracked consistently everywhere else in GlApi; the only raw binds,
  lines 1497/1509, 2278/2280, 2217/2290, 3204/3217, restore what they change). The same mod-side read already failed for `dsa`
  (C2: field compiled out, accessor answers null), so mod code cannot rely on reading this buffer's engine fields.
  Not proven which field read is wrong (handle or usage); the port below avoids both.
- The engine's own writes to the same kind of buffer work: vanilla `ProjectionMatrixBuffer.writeBuffer` uses
  `CommandEncoder.writeToBuffer` (ENG90 javap), and `GlCommandEncoder.writeToBuffer` (port class) is
  `device.directStateAccess().bufferSubData(handle, offset, src, usage)`, i.e. the engine reads its own handle.

### 2d. Why the first frames of a world can look fine elsewhere
In the 0-mod and fogB runs Polydium is not running, so vanilla `writeBuffer` fills the projection buffer and ground draws.

## 3. The port (real port, the feature keeps running)

| file | original class | what changes |
|---|---|---|
| `WC\ports-c10-b90\C10-Polydium-GlSubData.json` (copy: `C10\ports\C10-Polydium-GlSubData.json`) | `polydium-1.4.25+26.2.jar!org/polyfrost/polydium/client/perf/GlSubData.class` (1421 bytes, sha1 0ee8101f5b7c5c69a5243e8e89d5aad866917d1e) | ported class 2406 bytes, source `C10\src\org\polyfrost\polydium\client\perf\GlSubData.java` |

`applies` is unchanged. `write`: with a reachable DSA, the 26.2 call as before. Without it (Webcraft), the same bytes go to
the same buffer range through the engine, so no GL handle or usage is read from mod code:
1. `buffer.slice(offset, n).map(false, true)`, copy `src` into the view, close it. This is exactly Polydium's own third
   branch in `UniformRing.write` (map(false, true) + `ByteBuffer.put(0, src, pos, n)`). All ring buffers (level
   projection, global settings, DynamicGpuData rings) have MAP_WRITE (usage 130). The engine's `GlBuffer$Direct.map`
   uploads on unmap with its own handle.
2. If `map` refuses the buffer (`IllegalStateException`, thrown by `GlBuffer$Direct.map` insns 61-84 before any state
   change, "Buffer is not writable"), the write goes through 26.3's `RenderSystem.getDevice().createCommandEncoder()
   .writeToBuffer(slice, src)` (the staged vertex pool, `MixinStagedVertexDirectCopy`). The usage test is left to the
   engine's own check on purpose (mod-side field reads are what failed).
Nothing is switched off: the ring, the projection skip, the staged copies all still run; only the upload call changed.

**Order:** the entry has the same `original` as C6 final's GlSubData entry. `reapply.py` keeps the first entry per
original (`load_ports`, lines 127-141), so `WC\ports-c10-b90` must be passed **before** `B6\ports\50-c6-final` and
`B90 p1\ports\*` (e.g. copy it as `B6\ports\03-c10\` for b90-7). Task B7 owns the preview; I built none.

### Static checks (all run)
- `javac --release 25 -cp ENG90 -sourcepath WC\stubs` (C2's compile-only accessor stubs): OK. Every member reference
  resolves in beta.90's engine classes: `RenderSystem.getDevice()Lcom/mojang/renderpearl/api/device/GpuDevice;`,
  `GpuDevice.createCommandEncoder()`, `CommandEncoder.writeToBuffer(GpuBufferSlice, ByteBuffer)V`,
  `GpuBuffer.slice(JJ)`, `GpuBufferSlice.map(ZZ)`, `MappedView.data()/close()`, `ByteBuffer.put(ILjava/nio/ByteBuffer;II)`
  (javap of `C10\work\cls\...\GlSubData.class`). Class major 69, as the jar.
- ASM BasicVerifier over all 3 methods (`C10\tools\Verify.java`, C8's tool, ASM 9.10.1 from `webcraft-U1\menv\mixinlibs`): OK.
- `B6\tools\portcheck.py WC\ports-c10-b90`: 1 entry, 0 no match (original = the jar class).
- `C10\tools\dry6.py` = reapply `--dry-run` of b90-6's exact inputs (`B6\recipes6`, B6 ports, B90 p1 ports, P90-4) with
  `WC\ports-c10-b90` first: rc 0, `stock 26.3.3-beta.90 ports 604 ... recipes 148`, every recipe ok, nothing written
  (log `C10\work\dry6.log`). 604 = b90-6's count, so the C10 entry replaced C6's for that class, as intended.
- Injector target counts: none; this port changes a plain class, not a mixin. The mixins that feed it
  (`MixinLevelProjectionRing` on `ProjectionMatrixBuffer.writeBuffer` HEAD, `MixinProjectionUploadSkip`,
  `MixinGlobalSettingsUniformRing`) applied in qB1 with no left-out or pruned line.
Not checked statically: that the mapped upload lands before the level pass reads the ring (it is the path
`UniformRing` itself uses when GlSubData does not apply, so Polydium relies on it too).

## 4. Suspects checked and why they are cleared or ranked lower
- **OverflowAnimations** (`work\eff\overflowanimations-...`): `MixinLevelRenderer_SkyAdditions` (B4 port, entry 105)
  draws the void box after `SkyRenderer.render` and the blue void at TAIL of `lambda$addSkyPass$0`, both in the sky pass
  before terrain. The void box pipeline `OverflowAnimationsPipelines.VOID_BOX` uses `NO_DEPTH_WRITE`
  (`DepthStencilState(GREATER_THAN_OR_EQUAL, false)`, clinit insns 14-21, 410-413), so it cannot hide later terrain.
  `RenderDescriptor.createPass` (O1 port) opens a pass with no clear (insns 0-62). `MixinFogRenderer_VoidFog` only
  shortens fog when sky light/16 + (eyeY+4)/32 < 1 (insns 78-145), i.e. below about Y 28; the test player stands at Y 78.
  `MixinFogRenderer_OldMinY` changes the fog-colour min Y only. OA's mixins are in qC1, which has 0 no-buffer warnings.
- **PolyBlur** (core group, enabled by default, Hybrid): its world passes (`Mixin_CaptureWorldMatrices` at
  `LevelRenderer.render` RETURN, `Mixin_ApplyPhosphorBlur`) read and blit the main target after the frame graph ran
  (`FrameGraphBuilder.execute` is inside Webcraft's `LevelRenderer.render`, port javap offset 907), so it would blur
  terrain, not remove it. Also in halfA (0 warnings).
- **OBE, particle_core, sciophobia, overflowparticles, optigui, respackopts, noxesium**: all in qC1 (core + those 8),
  which shows no Polydium code and no no-buffer warnings; not read in depth. qC1 never joined (click path), so it is the
  cheapest run that clears them (section 5).
- **Polydium deferred sky** (`MixinDeferredSky` + `MixinSkyFarPlane`, C6 ports): Polydium draws the sky inside the
  level pass after solid terrain with far-plane pipelines (`SkyFarPlane$Pipelines.BEHIND_TERRAIN` = GEQUAL, no write;
  shader patch moves z to the far plane, `-gl_Position.w` on WebGL, which is far for 26.3's reversed depth per
  `ShaderUniforms` javadoc). It defers only when every sky shader was patched (`allPatched`) and OA's planar sky fog is
  off (`overflowSkyOverTerrain`). No defect found statically. **Next suspect if section 5 still shows sky only**:
  then probe `SkyFarPlane.hasDeferred()` / `isPatched("minecraft:shaders/core/sky.vsh")` in the world.

## 5. Shortest browser test (for JJ or the next allowed run)
Build: b90-6 inputs + `WC\ports-c10-b90` first (e.g. B7's next preview, or `C10\tools\dry6.py` without `--dry-run` and
with an output path). 140 jars + stand-ins, M1 server via relay, C8's corrected steps `scratch-c8\steps-b90-resp.txt`
(the set has packed_packs, so the Options/Resource Packs block stays). Add `evalfile:C:\Users\JJ\.kiro\crew\workspace\
webcraft-goal\E-tools\probe-nobuf.js` once right after `wait:Screen:400` (installs E7's no-buffer counter) and again
after the `w60` shot (reads it).
Pass: (1) `w60`/`f3` shots show ground; (2) the probe's `n` stays 0 (Console: no `bufferSubData: no buffer`);
(3) the log has `Applied source compatibility port: Polydium: GlSubData uploads through the engine ... (C10)`.
For JJ by hand: join `localhost:25599`, look for ground, and in DevTools Console check there is no
`bufferSubData: no buffer` warning.
Optional second run (clears the OA/OBE/particle_core/sciophobia group): `scratch-c8\sub-qC1.json` with the corrected
steps (no Options/Resource Packs block, Multiplayer at 500,456): expected ground, 0 warnings.

## 6. beta.93
At 08:11 AM PST `handover\B8-b93\HANDOVER.md` did not exist, so its change list was not read. The port touches only Polydium's
class and calls 26.3 API members, so it does not depend on Webcraft's beta; recheck the member list above against
beta.93's engine classes when B8 unpacks them.

## Files
- `C10\src\org\polyfrost\polydium\client\perf\GlSubData.java`, built class `C10\work\cls\...\GlSubData.class`
- `WC\ports-c10-b90\C10-Polydium-GlSubData.json` (+ copy in `C10\ports\`), writer `C10\tools\mkport.py`
- `C10\tools\eff.py` (effective b90-6 classes per jar), `C10\tools\logdiff.py`, `C10\tools\dry6.py`, `C10\tools\Verify.java`

Not done / risk: no runtime check (static only). If the GL handle is in fact fine and the failure is elsewhere in
GlApi, the mapped path still avoids the mod-side bind, but section 4's deferred-sky item is then the next place to look.
