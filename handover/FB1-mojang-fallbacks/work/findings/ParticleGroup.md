# ParticleGroup (net/minecraft/client/particle/ParticleGroup)

## 1. Fallback
- Restored: `<init>(Lnet/minecraft/client/particle/ParticleEngine;)V` (browser and harness sets match).
- Culprit: mod `particle_core`, `particle_core.mixins.json:ParticleGroupCountMixin`, handler
  `particle_core_modifyParticleMaxCount(I)I`, `@ModifyConstant(method="<init>", constant=@Constant(intValue=16384))`, priority 100000.
- Error: `Constant modifier method particle_core_modifyParticleMaxCount(I)I ... failed injection check, (0/1) succeeded. Scanned 0 target(s).`
- Other handler now in the restored body: polytone `ParticleGroupMixin.polytone$increaseEvictingQueueSize(I)I`,
  `@ModifyArg(method="<init>", at=@At(value="INVOKE", target="Ljava/util/ArrayDeque;<init>(I)V"), require=0)` (returns `arg*50`).

## 2. Why it failed on the port body
Mojang pushes `SIPUSH 16384` as the `ArrayDeque(int)` argument. The port replaces it with
`GETSTATIC WEB263_LOW_MEM; IFEQ; SIPUSH 256; GOTO; SIPUSH 1024` (diff lines 6-15). No `16384` int constant is left in `<init>`,
so the ModifyConstant finds 0 targets and `defaultRequire: 1` in particle_core.mixins.json makes it fatal.

## 3. What the port body does that Mojang's does not
- Only one change: the ArrayDeque's initial capacity is 1024 (256 when `minecraft.lowmem` or `web263.lowmemCull` is set)
  instead of 16384. Patch: `{"start":714,"delete":4,"insert":"WEB263_LOW_MEM ? 256 : 102"}` in
  `webcraft-b93src\patches\port263\net\minecraft\client\particle\ParticleGroup.json` (commit 46e63b0 "...WebGPU terrain buffer mirror bloat").
- This is a memory saving. It is not a limit: the real particle cap lives in `add()`, which the port keeps
  (`GETSTATIC WEB263_MAX_PARTICLES` = 16384, or 1024 in low-mem; `WEB263_RESERVOIR_START/SIZE`). ArrayDeque grows past its initial size.
- No browser hook, no threading, and no other port method depends on `<init>`'s value. `add()` reads only the static fields set in `<clinit>`, which is not restored.

## 4. Ruling: (b-perf), memory only, nothing functional
- What the woven `<init>` does now: `16384 -> particle_core config maxParticlesPerSheet (default 16384, PcConfigImpl
  `new ValidatedInt(16384, Integer.MAX_VALUE, 0, ...)`) -> polytone *50 = 819200`. So each ParticleGroup preallocates an
  819 201-slot array, about 3.3 MB at 4 bytes per slot or 6.6 MB at 8 bytes. The port body plus polytone alone would give 1024*50 = 51 200 slots (about 0.2-0.4 MB).
  There is one group per particle render type that has been used, so expect a few groups: roughly 10-25 MB of extra heap after particles appear.
  In low-mem mode this is pure waste, because `add()` still caps the group at 1024.
- Particle behaviour is unchanged, because the cap in `add()` is the port's either way.
- Port plan (fits the port body on the first try, and low-mem keeps the port's value):
  `ParticleGroupCountMixin.particle_core_modifyParticleMaxCount`: change `@Constant(intValue=16384)` to `@Constant(intValue=1024)`.
  It then hits the port's `SIPUSH 1024` on the non-low-mem branch only (`L1: SIPUSH 1024`) and leaves the low-mem `SIPUSH 256` alone.
  Result: desktop-equal capacity in normal mode, the port's 256 in low-mem mode, and no fallback.
  The other option is a plain `@ModifyArg(at=INVOKE ArrayDeque.<init>(I)V)`, which also fits but overrides both branches.
- Side note, outside the restored set: the port also turned `add()`'s `16384/12288/4096f` constants into statics, so polytone's
  `polytone$increaseParticleLimit` / `polytone$increaseParticleBand` (`@ModifyConstant(method="add")`, `require=0`) silently do nothing in
  the browser. Polytone's x50 particle limit is therefore not active. That is a separate decision. Under the fallback, only the preallocation
  x50 takes effect, which makes it worse than either the desktop or the port alone.

## 5. Evidence
- `work\diff\ParticleGroup.txt` (diff, PORT, WOVEN: `SIPUSH 16384; INVOKEVIRTUAL constant$...particle_core$modifyParticleMaxCount; ... modify$...polytone$increaseEvictingQueueSize`).
- `work\h\ParticleGroup-client.txt` lines with `[FB1 culprit]` / `[FB1 cause]`.
- `javap -c -p -v` of `me/fzzyhmstrs/particle_core/mixins/ParticleGroupCountMixin`, `net/mehvahdjukaar/polytone/mixins/ParticleGroupMixin`,
  `me/fzzyhmstrs/particle_core/PcConfigImpl` (bytecode 122 `sipush 16384`) from `work\modcp-noplugin.zip`. particle_core.mixins.json `defaultRequire: 1`.
- `javap -c -p -constants work\cls\ParticleGroup-port.class`: `add()` uses `getstatic WEB263_MAX_PARTICLES`; `static {}` sets 1024/16384, 256/4096.
