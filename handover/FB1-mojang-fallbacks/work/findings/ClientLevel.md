# ClientLevel (net/minecraft/client/multiplayer/ClientLevel)

## 1. Fallback
- Restored: `doAnimateTick(IIIILnet/minecraft/util/RandomSource;Lnet/minecraft/world/level/block/Block;Lnet/minecraft/core/BlockPos$MutableBlockPos;)V` (sets match).
- Culprit: mod `polydium`, `mixins.polydium.json:client.perf.MixinAnimateTickFluid`, handler `polydium$fluidFromState`,
  `@WrapOperation(method="doAnimateTick", at=@At(value="INVOKE", target="Lnet/minecraft/client/multiplayer/ClientLevel;getFluidState(Lnet/minecraft/core/BlockPos;)Lnet/minecraft/world/level/material/FluidState;"))`
  plus `@Local(ordinal=0) BlockState state`.
- Error: `Callback method polydium$fluidFromState(...) ... failed injection check, (0/1) succeeded. Scanned 0 target(s).` (defaultRequire 1).
- Other handlers now in the restored body (from WOVEN): polytone `wrapOperation$...polytone$extraParticles` (Block.animateTick) and
  lithium `redirect$...lithium$evaluateChanceEarly` (BlockState.isCollisionShapeFullBlock).

## 2. Why it failed on the port body
The port never calls `ClientLevel.getFluidState(BlockPos)`. It reads `ALOAD 14; INVOKEVIRTUAL BlockState.getFluidState()` (diff hunk @@ -54 +109: Mojang's
`ALOAD 0; ALOAD 7; INVOKEVIRTUAL ClientLevel.getFluidState` is replaced by that). So the WrapOperation has 0 targets.

## 3. What the port body does that Mojang's does not (all speed-ups, no browser hooks)
From the diff and the patch (`patches\port263\net\minecraft\client\multiplayer\ClientLevel.json`, inserts at 26310 / 27790):
- Early `RETURN` when `isOutsideBuildHeight(y)` and when `getChunk(...).isEmpty()`.
- Reads the block from the section: `LevelChunkSection.getBlockState(x&15,y&15,z&15)` instead of `level.getBlockState(pos)`. On an all-air
  section it uses `Blocks.AIR` and skips `Block.animateTick`, the fluid and the collision-shape work (`ILOAD 13 IFNE`).
- All-air section: returns early unless the dimension's ambient list (`web263AmbientBase`, cached by the port's `animateTick`) is non-empty or
  the section's biome palette `maybeHas(WEB263_HAS_AMBIENT_PARTICLES)`.
- Ambient particles come from `web263AmbientParticlesFromSection(section,pos)`, which uses single-biome and last-biome caches, instead of
  `environmentAttributes().getValue(AMBIENT_PARTICLES, pos)` per sample.
- `state.getFluidState()` instead of `level.getFluidState(pos)`. This is the same thing Polydium's mixin does (handler: `isDebug ? original.call(level,pos) : state.getFluidState()`).
- Dependencies: the port's `animateTick` (not restored) still sets `web263AmbientBase`, `web263TickUniformBiome/Ambient` and the low-mem sample
  counts (`WEB263_LOW_MEM ? 250 : 667`). Under the fallback those fields are just not read. Nothing breaks, and the low-mem sample cut stays.
- Behaviour note: the port skips ambient particles in empty chunks and above or below the build height, where Mojang would still roll them. The fallback restores Mojang behaviour there.

## 4. Ruling: (b-perf)
- Nothing functional is lost. Drip, fluid, marker and ambient particles use the same calls in the same order, and Polydium's own handler restores the
  `state.getFluidState()` shortcut.
- Lost: the section and biome short-cuts. `doAnimateTick` runs about 667 x 2 times per client tick (r=16 and r=32). Mojang's body does a chunk lookup for
  `getBlockState` and, for every non-full-collision position (almost every air sample), an `EnvironmentAttributeSystem.getValue(pos)` biome and
  attribute query. The port skips most of this in air sections and single-biome sections. Expect a measurable per-tick CPU cost in the browser.
  I could not measure the size offline; a profile of `ClientLevel.animateTick` with and without the fallback would decide it.
- Port plan: Polydium's mixin is already built into the port body, so the port just needs the injector to fit.
  Change `@At(target=".../ClientLevel;getFluidState(Lnet/minecraft/core/BlockPos;)...")` to
  `target="Lnet/minecraft/world/level/block/state/BlockState;getFluidState()Lnet/minecraft/world/level/material/FluidState;"`. This needs a handler
  signature for that call: `(BlockState state, Operation<FluidState> original)`, with the body `return original.call(state);` or `state.getFluidState()`.
  It hits the port's single `INVOKEVIRTUAL BlockState.getFluidState()` after `L20` (`ALOAD 14`). The simplest equivalent is `require = 0` on the existing
  annotation: it then injects nowhere on the port, which is correct because the port already does it. The only case it would differ is `isDebug` worlds,
  where Polydium calls the original anyway.
  The port's `@Local BlockState` would also resolve (slot 14, name `state`), so the handler keeps its `@Local(ordinal=0)`.

## 5. Evidence
- `work\diff\ClientLevel.txt`: diff hunks @@ -47,4 +40,66 (early returns, section, ambient base) and @@ -54,68 +109,143 (section getBlockState,
  `BlockState.getFluidState`, `web263AmbientParticlesFromSection`). WOVEN shows `wrapOperation$zbb000$polydium$fluidFromState$mixinextras$bridge$222`,
  `wrapOperation$zbi000$polytone$extraParticles`, `redirect$zzi000$lithium$evaluateChanceEarly`.
- `work\h\ClientLevel-client.txt` lines 116-118.
- `javap -c -p -v org/polyfrost/polydium/mixin/client/perf/MixinAnimateTickFluid` (from `work\modcp-noplugin.zip`): bytecode 0-34 as quoted.
- `handover\C-polydium\logs\fitcheck.txt:22` already lists `perf/MixinAnimateTickFluid ... [port]`.
