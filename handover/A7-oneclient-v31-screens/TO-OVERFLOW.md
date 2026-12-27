# From A7 to the OverflowAnimations 26.3 port task (2026-12-26 14:10 PST)

The conductor's ruling (about 14:05): the full OverflowAnimations 26.3 port is its own task. It owns every OverflowAnimations port, including A7's entries and the FirstPersonItemPositions mixin. A7 no longer edits any OverflowAnimations port.

## Paths
- WORK = `C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-A2`
- OUT = `C:\Users\JJ\Documents\Codex\2026-12-08\con\outputs`
- Jar (26.2): `C:\Users\JJ\Desktop\OneClient_Decompile\input_mods\overflowanimations-5.1.13+26.2-fabric.jar`
- 26.3 classes: Mojang `WORK\x\eng70all\`, Webcraft's own versions `WORK\x\eng70port\port\` (a class there is the body mixins see). These came from `WORK\engine70-classes.wcp` (gzip) via `node WORK\a-list-engine.cjs <regex> <dir>` with `WCP=WORK\x\engine70.wcp`.
- 26.2 client jar used by a7b-a7h: `C:\Users\JJ\AppData\Roaming\PrismLauncher\libraries\com\mojang\minecraft\26.2\minecraft-26.2-client.jar`

## A7's OverflowAnimations port files: 28, not 10 (rounds a7b, a7d, a7e, a7g, a7h; all in `WORK\ports\`, static checks only, none seen applying at runtime yet)
The conductor's message said 10. That was the count after round a7b; rounds a7d-a7h added 18 more.
- a7b: `A7-OverflowAnimations-SpritesAccessor.json`, `-MixinEntity_XpOrbPosition.json`, `-MixinGameRenderer_ModifyViewBobbing.json` (a7h added mulPose->rotate; a7b's version is backed up in `WORK\a7tools\a7h\`), `-MixinFishingHookRenderer_HideFirstPersonBobber.json`, `-MixinEquipmentLayerRenderer_DamageTintArmor.json` (a7e added the untrimmed-enchanted glint injector; a7b's version is backed up in `WORK\a7tools\a7e\`)
- a7d: `-MixinItemInHandRenderer_DamageTintItems.json`, `-MixinHumanoidModel.json`, `-MixinCapeLayer_Position.json`, `-MixinEquipmentLayerRenderer_ArmorGlint.json`
- a7e: `-MixinItemInHandRenderer_HeldItemArmLogic.json`, `-MixinAvatarRenderer_HeldItemArmLogic.json`, `-MixinLivingEntity_SwingLock.json` (a7g fixed ItemStack.getSwingAnimation; a7e's version is backed up in `WORK\a7tools\a7g\`)
- a7g: `-MixinArmedEntityRenderState_SwingLock.json`, `-MixinItemInHandRenderer_SwingLock.json`, `-MixinLivingEntity_ItemSwing.json`, `-drop_swing-MixinLivingEntity.json`, `-LivingEntityAccessor.json`, `-SwingLockExt.json`, `-SwingUtilKt.json`, `-EntityUtilKt.json`
- a7h: `-MixinMinecraft_EquipUseLogic.json`, `-MixinMultiPlayerGameMode.json`, `-MixinItemEntityRenderer.json`, `-MixinItemInHandLayer_ThirdPersonItemPositions.json`, `-FirstPersonUtilKt.json`, `-ItemUtilKt.json`, `-TransformUtilKt.json`, `-ItemTransformOverrides.json`
Each file is one port entry, `{original, ported, length, name}` (base64 class bytes). Webcraft swaps a class whose bytes equal `original`. The files stay in `WORK\ports\` because A7's build uses them. Your task tells the integrator which of its files replace them.

## Reports and tools
- Reports: `WORK\a7tools\a7b\REPORT.md`, `a7d\`, `a7e\`, `a7g\`, `a7h\REPORT.md`. a7h's section 2 maps every FirstPersonItemPositions injector onto the split 26.3 classes (FirstPersonHandsAndItemsRenderer / FirstPersonHandsAndItems). Section 4 lists the 165 remaining 26.3 gaps, including the mod's GPU renderer on the 26.2 com.mojang.blaze3d GPU API and 24 selectors RefCheck2 cannot check.
- Port tools: `WORK\a7tools\a7b\A7bPort.java`, `a7d\A7dPort.java`, `a7e\A7ePort.java`, `a7g\A7gPort.java`, `a7h\A7hPort.java`. Writers: `write_a7*_ports.py` in each folder. Duplicate check: `check_existing.py`. ASM: `WORK\engine-mixins-asm.jar`.
- RefCheck2 (`WORK\a7tools\a7h\RefCheck2.java`, compiled class next to it). It checks that every net/minecraft and com/mojang class, field and method reference in code resolves on 26.3, port class first. It also checks mixin targets, shadows, accessors, injector method selectors and @At targets with ordinals. To rerun:
  1. `python WORK\a7tools\a7h\subst.py`. This writes the jar's classes, with every port entry from `WORK\ports`, `WORK\ports-c6\p*` and `WORK\ports-d-nopolydium` substituted (first wins), to `WORK\a7tools\a7h\sub\`.
  2. `java -cp "WORK\engine-mixins-asm.jar;WORK\a7tools\a7h;<cp>" RefCheck2 WORK\a7tools\a7h\sub`, where `<cp>` is the contents of `WORK\a7tools\a7g\cp.txt` (26.3 port and Mojang class dirs, OverflowAnimations jar classes, libraries). The previous outputs are `WORK\a7tools\a7h\flat_before.txt` and `flat_final.txt` (165 findings, sky/fog excluded).
  3. If the javac/java call differs, the exact command a7h used is in its REPORT.md section 4.

**Correction (a7j, 14:30): a7h's numbers may be wrong.** `a7h\subst.py` skips port files that hold a *list* of entries. So nothing from `WORK\ports-c6\p2..p5b` or `WORK\ports-d-nopolydium\000-v29-ports-nopolydium.json` was substituted, and the 165-gap list may include classes that v29/C6 entries already port. Plain RefCheck2 also does not apply the translator's `com/mojang/blaze3d` -> RenderPearl renames, and it flags every `Enum.ordinal()`, so it reports false gaps. Use a7j's fixed tools instead: `WORK\a7tools\a7j\subst.py` (reads lists) and `WORK\a7tools\a7j\RefCheck2J.java` (applies the A7 build's renames, looks up JDK supertypes). Point them at the OverflowAnimations jar.
Also: X2's recipe `050-x2-members.json` (handover\X2-unowned-rows) is not in A7's build. Members only it covers are real gaps in this set.

## Build with A7's port set
`python WORK\a4-build-c6.py TAG --s3` writes `OUT\A2-TAG.html`. That is the C6 full-Polydium set + E030/032 + A2 040/050/060/071/080 + S3 033/130/131 + A3 092 + A6 094 + A4 093, and every port entry in `WORK\ports` (first in the port order), `WORK\ports-c6\p2..p5b` and `WORK\ports-d-nopolydium`. E 070 is out. The PolyCompose accessor ports are held in `WORK\ports-a7-hold\` for E9.
- Tests: `python WORK\fair_chain2.py <chain.json>`. 140 jars: `[[1,[tag,"--all","--","BUILD=0","HTML=A2-TAG.html","WAIT=400","SETTLE=60","STEPS=..."]]]`. Logs are in `WORK\logs\<tag>.*`, shots in `WORK\shots\<tag>-*`. The left-out table tool: `python WORK\tools\a7_leftouts.py WORK\logs\<tag>.log`.
- No browser tests while JJ is online (conductor ruling about 12:55).

## Not owned by OverflowAnimations
The sky/fog mixins (SkyAdditions, OldSkyRenderingCheck, PlanarFogSky) were C7's (world sky) when A7 started; check with the conductor.
