# sa-nb report (LO1 sub-task): NBTac DecoratedPotRendererFields

| Entry | Verdict | Port file | 26.2 -> 26.3 change | Evidence | Risks |
|---|---|---|---|---|---|
| NBTac `nbtac.mixins.json` `fields.DecoratedPotRendererFields` -> `net.minecraft.client.renderer.blockentity.DecoratedPotRenderer` (was left out: InvalidAccessorException, no `DECORATED_POT_SPRITES`) | ported (accessor and its caller) | `sa-nb\ports\nbtac-DecoratedPotRendererFields.json` (list of 2 entries: `DecoratedPotRendererFields`, `PotDecorationType`) | 26.2: `@Accessor static Map<ResourceKey<Item>,SpriteId> getDECORATED_POT_SPRITES()` (an item -> pot pattern sprite map). 26.3 has no such map. Its item -> pot sprite lookup is the private instance method `DecoratedPotRenderer.getSideSprite(Optional<? extends ItemInstance>)`, which reads `PROVIDES_POTTERY_PATTERN` -> `DecoratedPotPattern.assetId()` -> `Sheets.DECORATED_POT_MAPPER` and returns the blank side for an item without a pattern. The mixin is now `@Invoker("getSideSprite") SideSprite invokeGetSideSprite(Optional<? extends ItemInstance>)` on the same target. The caller `PotDecorationType.getBasicSuggestions` still adds BRICK first. It then gets the live `DecoratedPotRenderer` from `Minecraft.getBlockEntityRenderDispatcher().getRenderer(state with blockEntityType = BlockEntityTypes.DECORATED_POT)`, casts it to the mixin interface, and suggests every item whose `getSideSprite(Optional.of(new ItemStack(item)))` is not the blank side (`getSideSprite(Optional.empty())`). Items without `PROVIDES_POTTERY_PATTERN` are skipped before the call, because getSideSprite would return the blank side for them anyway. | eng90 javap: `private DecoratedPotRenderer$SideSprite getSideSprite(Optional<? extends ItemInstance>)`, descriptor `(Ljava/util/Optional;)Lnet/minecraft/client/renderer/blockentity/DecoratedPotRenderer$SideSprite;`, identical to the invoker's descriptor (javap -v of the ported interface). No `port\` version of DecoratedPotRenderer exists, so the plain eng90 class is the target. FitCheck (webcraft-C\tools\FitCheck.java, eng90, 26.3 client jar, D-beta70 relocations): ported jar `OK fields/DecoratedPotRendererFields net/minecraft/client/renderer/blockentity/DecoratedPotRenderer`; original jar `NEITHER ... accessor dECORATED_POT_SPRITES`. FitCheck only matches the invoker by name; the descriptor match is the javap line above. ASM `CheckClassAdapter.verify` (SimpleVerifier, eng90 + nbtac jar): both classes OK. Both `original` fields equal the jar's class bytes. For PotDecorationType, the `original` is also byte-identical to the 20-B4 entry's `original` (checked True). | See the notes below. |

## Superseded 20-B4 entry
`handover\B90-beta90\p1\ports\09-U1-20-B4\20-B4.json`, list index 20, name "NBTac: pot decoration suggestions from the 26.3
PROVIDES_POTTERY_PATTERN item component". It has the same `original` as this port's PotDecorationType entry. `reapply.py load_ports`
keeps the first entry seen for an `original` and skips later ones, so the parent build must load `sa-nb\ports` before
`09-U1-20-B4`, or drop index 20 from 20-B4.json. Otherwise the 20-B4 bytes win, and the invoker exists but nothing calls it.

## Notes and risks
- `DecoratedPotRenderer$SideSprite` is package-private in 26.3. The interface and the caller only name it in method descriptors.
  The caller keeps the result as `Object` and compares it with `Objects.equals`, so no checkcast or access to SideSprite is emitted.
  javac needed a compile-only stub (`src\stub\...`). `tools\Finish.java` removed the stub's InnerClasses entry from both classes,
  because eng90's own DecoratedPotRenderer lists none.
- Mixin generates the invoker body inside DecoratedPotRenderer. Calling it uses the renderer's own `sideCache` and sprite getter,
  the same as rendering a pot.
- Fallback: if the block-entity renderers are not loaded yet (null dispatcher, or no pot renderer in the map), the caller lists
  items by `PROVIDES_POTTERY_PATTERN` alone, which is what 20-B4 did. The 26.2 code listed only BRICK when its map was null.
- Class files are version 65 (`--release 21`). The jar's own classes are compiled with the JAVA_25 compatibility level.
- Not checked: a real Mixin apply at runtime, and a browser run (the parent does those). The suggestion list was not compared
  live; going by the code, it is the pottery sherds plus BRICK, the same set as 26.2.

Sources: `sa-nb\src\java\...` (port sources), `sa-nb\src\build\` (final classes), `sa-nb\src\nbtac-ported.jar` (jar used only
for FitCheck), `sa-nb\tools\Finish.java`.
