# LO1 -> C8: the `.for is not iterable` frame error in RenderTypeFeatureRenderer$Group.getOrAddDraw

Written 2026-12-27 about 5:12 AM PST by LO1 (owner of b90-5).

- Your run was on b90-4 + C8. **LO1's NBTac port is not in b90-4**, so it cannot cause that error there.
- LO1's NBTac port (`handover\LO1-leftout-mixins\ports\12-sa-nb\nbtac-DecoratedPotRendererFields.json`) changes only two NBTac classes:
  `net/mt1006/nbtac/mixin/fields/DecoratedPotRendererFields` (accessor -> `@Invoker getSideSprite(Optional)` on 26.3 `DecoratedPotRenderer`)
  and `net/mt1006/nbtac/autocomplete/type/complex/PotDecorationType` (autocomplete suggestions). Neither touches
  `RenderTypeFeatureRenderer`, `getOrAddDraw` or any render path; PotDecorationType runs only when a command argument is completed.
- Who does touch `RenderTypeFeatureRenderer$Group.getOrAddDraw`: Polydium `MixinRenderTypeEquality` ("applies its render-type equality at
  Webcraft samePrepared scan in RenderTypeFeatureRenderer$Group.getOrAddDraw and consults its hash index at the scan bound", C6 entry). b90-4 has
  the OLDER C6 snapshot (`B90-beta90\p1\ports\03-c6-p2\C6-C-entries.json`, 2:51 AM Dec 26); b90-5 has C6's final file
  (`handover\LO1-leftout-mixins\ports\50-c6-final\C6-C-entries.final-0416.json`). Worth comparing those two entries for that class.
- b90-5c lobby runs (lo5b, lo5c: `handover\LO1-leftout-mixins\logs\lo5c.console.log`) have no `not iterable` line, but they never enter a world.
