# Repro: class-mixin injectors never apply to Webcraft's early-defined game classes (GuiRenderer)

Written 2026-12-25 17:3x PST by task A2, for the world-loading task (owner of `webcraft-E\recipes\030-accessor-ifaces.json`, the early-class pass).

## Build
- `C:\Users\JJ\Documents\Codex\2026-12-08\con\outputs\A2-b10b.html`: stock beta.70 (`D-webcraft-26.3.3-beta.70.html`), D 010 + 020, E 030, A2 recipes 040/050/060/**070**, D ports + `webcraft-A2\ports-v2`. `A2-all8.html` and `A2-b10a.html` show the same result.
- Rebuild: `python a2-build.py b10b --no-a-ports --ports ...\webcraft-A2\ports-v2 --recipes ...\recipes\040-A2-queue-iterator-remove.json --recipes ...\050-A2-narrator-speech.json --recipes ...\060-A2-native-nbt-alloc-mixins.json --recipes ...\070-A2-plugin-mixins-targeting.json` (in `C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-A2`).
- Recipe 070 adds the mixins an `IMixinConfigPlugin.getMixins()` lists (PolyCompose's `PolyComposeMixinPlugin`) to `mixinsTargeting`, so E030's passes see them.

## Jar set
`webcraft-A2\a-pp6.json`: fabric-api-0.161.0+26.2, fabric-language-kotlin-1.14.2+kotlin.2.4.21, OneConfig-26.2-fabric-1.9.5, polycompose-26.2-fabric-3.0.10, polyplus-2.4.1+26.2, Resourcify (26.2-fabric)-1.8.7, plus `C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-A\standins\webcraft-awt-standins.jar`.

## Run
`python a2-cycle.py b10b a-pp6.json -- BUILD=0 WAIT=400 SETTLE=40 STEPS=...\webcraft-A2\steps-b9d.json`. The steps file waits for the PolyPlus screen, then evaluates the probe `C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-A2\probe-kept.js` in the page and takes screenshots. Output is in `logs\b10b.stdout` (EVAL lines) and `shots\b10b-card.png`.

## Injectors that do not apply
Mixin `org.polyfrost.compose.minecraft.mixin.render.Mixin_GuiRendererKeptMeshes` (listed by `PolyComposeMixinPlugin.getMixins()`), target `net/minecraft/client/gui/render/GuiRenderer` (defined early, and ported by Webcraft):
- `polycompose$noteKept`: `@Inject addElementToMesh` TAIL, calls `KeptMeshes.added`
- `polycompose$drawKept`: `@Inject executeDraw` HEAD, cancellable, calls `KeptMeshes.execute` (A2 port `A2-Mixin_GuiRendererKeptMeshes.json` declares the 26.3 `GuiRenderer$Draw` argument)
- `polycompose$splitForGlass`: `@WrapMethod executeDrawRange`
- `polycompose$notePrepare`: `@Inject prepare` HEAD
- `polycompose$beginFrame` / `polycompose$endFrame`: `@Inject render` HEAD / TAIL, which call `KeptMeshes.endFrame`
- plus the `KeptMeshScissor` interface method `polycompose$enableScissor` (E030 can add this one because it is a new method)

The same applies to the other class mixins on early classes that PolyCompose's plugin lists, for example `Mixin_GuiRenderStateStacking` on `GuiRenderState`. Those are also why A's ports 8-11 still carry their stacking skip.

## Expected
The injectors are merged into GuiRenderer's existing methods, as on desktop. `KeptMeshes.endFrame` runs once per GUI render, so `frame` and `pass` count up and the dirty arenas upload. Kept meshes are drawn through `executeDraw`, and the OneClient card is drawn.

## Actual
- Log: "Mixin accessor interfaces added to 7 early-defined game class(es), 30 accessor/invoker method(s): BufferBuilder<-BufferBuilderAccessor, GuiRenderer<-GuiRendererAccessor, ..." and no line for Mixin_GuiRendererKeptMeshes.
- `probe-kept.js` after the card screen: `{"alive": 141, "arenas": 1, "dirty": 3, "byDraw": 0, "frame": 0, "pass": 0, "submitted": 1}`. frame=0 and pass=0 mean endFrame never ran, and byDraw=0 means `added` never ran.
- Because `BufferBuilderAccessor` is present, `BlazeRenderer.Mesh.buildVertices` captures each repeated mesh into the arena, and from then on it writes no vertices. Nothing draws the arena, so the card shows only its blur (`shots\b10b-card.png`).
- Cause in E030: its early-class duck pass (`V.transform(t, raw)`, then `q.addMethod` only for methods the class does not have yet) skips every existing method, so injected bodies of `render`, `executeDraw`, `addElementToMesh`, `prepare` and `executeDrawRange` are dropped.

## Check after a fix
Rebuild with 070. probe-kept.js should show frame and pass rising between its two evaluations, and dirty at 0, and `shots\<tag>-card.png` should show the card text and buttons.

## Second case, 140 jars (all9, 2026-12-25 17:5x): mixin field initializers on early classes
Build `OUT\A2-all9.html` (070 out), `--all` jars. Lithium's `mixin.experimental.entity.block_caching.EntityMixin` adds `private final VicinityCache vicinityCache = new VicinityCache()` to `net/minecraft/world/entity/Entity`. Entity is defined early, so the field exists but its initializer, which Mixin merges into `<init>`, never runs. The early pass skips `<init>`. The lobby avatar's tick then fails: "Lobby entity minecraft:player failed during tick [java/lang/NullPointerException: Cannot invoke updateCache(Lnet/minecraft/world/entity/Entity;)V on null]" (`VicinityCacheProvider.getUpdatedVicinityCache`). That is followed by "Lobby scene tick failed, returning to the menu [net/minecraft/ReportedException: Exception while adding particle]" and "The lobby can't run, using the vanilla title screen until the next launch" (`webcraft-A2\logs\all9.log`). Expected: the field is set for every Entity, as on desktop. The same gap probably affects in-world entity ticks with lithium.
