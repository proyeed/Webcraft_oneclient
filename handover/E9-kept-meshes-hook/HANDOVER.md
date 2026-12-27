# E9: PolyCompose kept-mesh card at 140 jars, executeDraw hook point (world-loading task E, item it_afb968ac)

Started 06:52 Dec 26, budget 150 min (due ~09:20). Follows E8 (`HO\E8-kept-meshes-card\HANDOVER.md`, left as it is).
Paths: ET = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\E-tools`, WORK = `\\?\C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-E`,
OUT = `C:\Users\JJ\Documents\Codex\2026-12-08\con\outputs`, HO = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover`,
U1 = `C:\Users\JJ\.kiro\crew\workspace\webcraft-U1-src` (beta.84 source, read only).

## 1. Why Webcraft's own GUI draw path skips drawKept (source reading, U1 translator)

`U1\target_teavm_263\wasm-gc\minecraft-web-jvm-translator.js` (the readable form of the HTML's `js_translator.js`):
- **Splitting** (`OWN_BODY="web$own$"`, line ~80451, and the split loop ~81050-81105): when Mixin only puts code in front of
  a method or before its returns, Webcraft runs that code in JavaScript and then the engine's own copy of the method,
  `web$own$<name>`. The engine copy calls the class's other methods **inside the engine**.
- **No engine counterpart for executeDraw** (`redirect`, ~80066): a changed method without an engine hook slot is either
  `unhooked` ("no hook for ...") or, when only translated bytecode reaches it, `bytecodeOnly`. E6/E7's engine probe listed
  `GuiRenderer.executeDraw(...)` under `bytecodeOnly` and `whole`: its merged JavaScript body (with
  `handler$...$polycompose$drawKept` at HEAD) exists, but only JavaScript callers reach it.
- In E-c17, `executeDrawRange` is split (`web$own$executeDrawRange` in GuiRenderer's method table, E8-m6), because another
  mod puts code in front of it. So for every `GuiRenderer$Draw` the engine copy of executeDrawRange calls Minecraft's own
  executeDraw, and PolyCompose's drawKept never runs. Kept meshes emit no vertices of their own once captured (E8 section 6),
  so the card's Draws are empty.
- In c6a nothing is captured (kept-mesh mixin not applied), so the same path draws the card from its vertices.

## 2. The fix: recipe 095 (beta.70), real hook point

`WORK\recipes\095-split-callers-of-changed.json`, built by `ET\mkrecipe-095.py`, anchored in the split loop of the
transformer (`c.push(j))}}}for(let t of f){var y=p.findIndex(`, exact x1 in beta.70):
- Before splitting, each split candidate's **original** body is scanned for `invokevirtual/special/static/interface` of a
  method of the same class that this transform changed (any edit key other than itself). Such a method is run **whole**
  from its transformed bytecode instead of split, so its calls go through the class's method table and reach the
  Mixin-merged callee (here: executeDrawRange -> merged executeDraw -> drawKept HEAD, cancellable through its own
  CallbackInfo, exactly as Mixin wove it).
- Methods whose same-class callees no mixin changed are split as before; Minecraft's own code runs unchanged where no mixin
  targets it. Nothing is switched off, no mod code removed. Each method moved to whole is logged as
  `[E-095] <class>.<method> runs whole: its body calls <callee>, which a mixin changed`.
- Build: `ET\mkc17.py c18` with `E_EXTRA_RECIPES=<095>` -> `OUT\E-c18.html` (C6 set, 070, no 071, my GlDeviceAccessor
  port entries, + 095); reapply: `ok E-split-callers-of-changed exact x1`.

## 3. Runs

| Run | Build | What |
|---|---|---|
| E9-c3 | c6a (`OUT\C2-c6a.html`), `ET\stepe9c.ps1`, `ET\probe-drawcount.js` | WebGL draws inside GuiRenderer.draw() per call + byDraw, control. Queued 06:55. |
| E9-a1 | E-c17, `ET\stepe9a.ps1` | same, before the fix. Queued 06:55. |
| E9-b1 | E-c18 (+095), `ET\stepe9b.ps1` | same, with the fix; shot after the lobby. Queued 06:58. |

## 4. beta.84: patch extended (`ET\beta84-patch\E5-hook-points.patch`)

- First hunk (E5): `mixin net/minecraft/client/gui/render/GuiRenderer executeDraw` in `scripts/mod_engine/mixins.txt`
  (hunk header corrected to `@@ -797,2 +797,3 @@`; the earlier file kept as `E5-hook-points.before-E9.patch`). With that
  hook slot, the engine's own executeDrawRange reaches the merged executeDraw through the slot.
- Second hunk (new): `target_teavm_263/wasm-gc/minecraft-web-jvm-translator.js`, `planClass`, right after the loop that
  collects split candidates: the same rule as recipe 095 in readable form (a split candidate whose original body invokes a
  same-class method changed by the same transform runs whole; logged `[E-095] ... runs whole`). It covers callees that have
  no hook slot.
- `git apply --check -v` against U1 HEAD b6238a8: both hunks clean. `node --check` of the patched translator: OK. Not
  built or run on beta.84 by me (the beta.84 source task owns that build). Notes in `ET\beta84-patch\NOTE.md`.

## 5. Step 3 build (A6's a6j1 set)

- `ET\mk-a6e.py` (my copy of A2's `a4-build-c6.py`, run without A2's lock wrapper; repack only): A6's a6j1 recipe list
  (C6 set, E 030 pinned, E 032, A2 040/050/060/080, A3 092, A4 093, A6 094, B3 zip, C3 047) with A2's 071 replaced by my
  070 and my 095 added; ports: my `ET\ports-e7` (GlDeviceAccessor, RenderTargetFbo) first, then A2's a6j1 port list
  unchanged (A2 ports, C6 p2-p5b with the Polydium-only scoped renames, D v29 without Polydium switch-offs); D's GPU
  relocations. Output `OUT\E-a6e1.html` (reapply: `E-plugin-mixins-config`, `E-split-callers-of-changed`,
  `A6-renderiteminhand-native-hooks` all exact x1).
- Run step: `ET\stepe9d.ps1` (140-jar profile copy `ET\prof-e9b`, A's whole stand-in jar seeded, lobby + probe-drawcount +
  probe-kept + shots at +10 s, +30 s, +60 s).

## 6. Step 1 result: the proof (E9-a1 06:58-07:06, E9-c3 07:06-07:11)

`ET\probe-drawcount.js`: engine pre/post watches on `GuiRenderer.draw()`, WebGL `drawElements/drawArrays(+Instanced)/drawRangeElements`
counted between entry and exit, `KeptMeshes.byDraw` size read at draw() exit (before render() TAIL clears it), and WebGL
draws per animation frame. Over 5 s on the lobby with the card up:

| | E-c17 (070, no 071, kept-mesh mixins on) | c6a (071, kept-mesh mixins held back) |
|---|---|---|
| draw() calls | 53 | 51 |
| WebGL draws inside each draw() call | **0** (all 12 samples) | **1** (all 12 samples, 1 vertex buffer) |
| `KeptMeshes.byDraw` at draw() exit | **1** (a kept mesh mapped to a Draw) | 0 |
| WebGL draws per frame (12 frames) | 21, 21, 28, 21, 20, 23, 21, 21, 25, 21, 21, 28 | 22, 22, 23, 22, 21, 27, 22, 22, 23, 22, 22, 29 |
| card | blank (E8 shots) | drawn (E8-c1 shot) |

So in E-c17 the GUI draw issues no WebGL draw at all while a kept mesh is mapped to its Draw: the vanilla Draw is empty
(captured meshes emit no vertices) and drawKept, which would draw the kept arena and cancel, never runs. c6a's one GUI draw
per frame (the card) is the draw that is missing (per-frame totals one lower in E-c17). drawKept does not run: confirmed.
Logs `ET\E9-a1-console.log`, `ET\E9-c3-console.log` (`[E9-draws]` lines), outputs `ET\E9-a1.out`, `ET\E9-c3.out`.

## 7. First fix try too broad (E9-d1, 07:13-07:25): narrowed

- E9-d1 on `OUT\E-a6e1.html` with the first 095 (any same-class callee changed by a mixin): **818** methods moved to whole
  (`[E-095]` lines: Window.setMode, Window.<init>, CrashReport, SystemReport.<init>, Camera.*, ...), and the start ended on
  TitleScreen -> WebModErrorsScreen (no lobby in 300 s). Most of those callees have engine hook slots, so the engine's own
  copies already reach their mixins; moving the callers whole was not needed and broke the start.
- Narrowed rule (recipe 095 rebuilt, beta.84 hunk updated the same way): the callee must also be one the engine cannot reach
  through a hook, i.e. the transformer's own `about(callee).never` (no engine counterpart and original-only, or the engine
  marks it never-hookable) - the same condition that puts a changed method on the `bytecodeOnly` list (26.3
  GuiRenderer.executeDraw). Log: `[E-095] ... runs whole: its body calls <callee>, which a mixin changed and the engine has
  no hook for`.
- Rebuilt `OUT\E-a6e2.html` (`ET\mk-a6e.py a6e2`, 095 exact x1); run E9-e2 (`ET\stepe9e.ps1`) queued 07:27.

## 8. E9-e2 (07:44-07:49, `OUT\E-a6e2.html`, narrowed 095)

- Start reaches the PolyPlus lobby (132 s), `[E-095]` fires **once**: `GuiRenderer.executeDrawRange$mixinextras$wrapped$100(...)
  runs whole: its body calls executeDraw(...), which a mixin changed and the engine has no hook for` (the MixinExtras copy of
  executeDrawRange that PolyCompose's splitForGlass WrapOperation calls). Nothing else moved.
- But the card is still blank (`OUT\E9-e2-lobby2.png`) and the draw count is unchanged: 0 WebGL draws inside draw(),
  byDraw 1 (52 draw() calls). So making the caller whole was not enough by itself, or the GUI draw does not go through that
  copy. Next run E9-f1 (`ET\stepe9f.ps1`, `ET\probe-chain.js`) counts calls through GuiRenderer's JavaScript method table
  (counting wrappers around draw, executeDrawRange and its Mixin copies, web$own$*, executeDraw, the drawKept handler).

## 9. E9-f1 / E9-g1 (07:56-08:20): where the GUI draw really goes

- `ET\probe-chain.js` / `ET\probe-fn.js` read GuiRenderer's JavaScript method table (entries appear there on first call)
  after the lobby has drawn ~150 s. Present: `web$own$<init>`, `web$own$render()V`, `web$own$prepare()V`,
  `web$own$preparePictureInPicture()V`, `web$own$endFrame()V`, `mixinextras$bridge$mainRenderTarget$99` (LegacyTarget's
  WrapOperation inside draw()), and **`executeDrawRange(Supplier,RenderTarget,GpuBufferSlice,int,int,boolean)V`**.
  Never called (no table entry): `executeDrawRange(...II)V` (the 5-argument one PolyCompose's @WrapMethod splitForGlass
  wraps), its MixinExtras copy `executeDrawRange$mixinextras$wrapped$100` (the one 095 moved to whole), the
  `mixinextras$bridge$...wrapped$100$101`, `executeDraw(Draw,RenderPass)V` and `handler$fog000$polycompose$drawKept`.
  The methodDefs for executeDraw and the wrapped copy exist with code; they are simply not reached.
- So the GUI draw path is: render (split, engine body) -> draw() (whole, JavaScript, LegacyTarget's changes run) ->
  **`executeDrawRange(..., boolean)`**, a 6-argument executeDrawRange that exists in Webcraft's class bytes of GuiRenderer
  (also in c6a, E8-c2 defs) but not in Mojang's 26.3 class (`webcraft-A\engine-all` javap: only the 5-argument one). The
  port changed the signature of executeDrawRange, so the draw() that Mixin transformed (from the port's bytes) calls the
  6-argument one, and both the 5-argument executeDrawRange that PolyCompose wraps and Mojang's executeDraw that
  PolyCompose injects into are kept in the pack as retained originals that nothing calls.
- Webcraft has a mechanism for this, `restoreCallers` ("When the port changed the signature of a call, the old method may
  have no compatible engine entry. Reconnect direct callers after all targets have been transformed. Never replace a caller
  already changed by a mixin."). Here the caller (draw) **is** changed by a mixin (LegacyTarget), so it is not restored, and
  PolyCompose's executeDrawRange/executeDraw changes stay dead. Recipe 095 does not reach this case (it fixes split
  callers; this caller is whole and calls another signature).
- Corrected cause, replacing section 1's last two bullets: drawKept never runs because Webcraft's port of GuiRenderer
  draws through a changed-signature executeDrawRange(..., boolean); Mixin's handlers on the 5-argument executeDrawRange and
  on executeDraw (signature-retained originals) are never called. The E5 hook slot for executeDraw does not change that on
  its own either, because the port's 6-argument executeDrawRange (engine body) is what draw() calls.

## 10. What the real fix needs (not done, out of item time)

- In the transformer, for a class whose port changed a signature: when a mixin changed both a caller (draw) and the
  retained original callee (executeDrawRange 5-arg, executeDraw), the caller must call the retained original (Mojang's
  signature) so the callee's mixins run, i.e. run Mojang's draw() body as Mixin transformed it from **Mojang's** bytes
  rather than from the port's bytes, or have the port's 6-argument executeDrawRange delegate to the transformed 5-argument
  one and through it to the merged executeDraw for each Draw (keeping the port's extra boolean's meaning). Which of the two
  is right depends on what the port's boolean does (read the port's executeDrawRange(..., Z) body in Webcraft's class
  bytes; `E.classBytes(G)` vs `E.officialBytes(G)` in the page, see `ET\probe-kept3.js`).
- Recipe 095 stays useful and narrow (moves exactly the wrapped copy, logs it), but it is not the card fix; I would not
  hand it over alone. The beta.84 patch's second hunk is the same rule; the first hunk (executeDraw hook slot) is still
  needed for engine callers of executeDraw.

## Status (08:25)

Step 1 done (numbers in section 6). Step 2: a hook-point fix was written (095 + patch) and run, but it does not reach the
real call path, which goes through the port's changed-signature executeDrawRange(..., boolean) (section 9). Step 3 not met:
card blank on `OUT\E-a6e2.html` (a6j1 set, 070, no 071, 095) in `OUT\E9-e2-lobby2.png`; `ready-kept-meshes.txt` not
written. Note for the NPE check of a later pass run: E-a6e2 has one NPE kind not in c6a, `AN: field initializer of
dev/jfronny/respackopts/mixin/cachetag/PathPackResourcesMixin ... NullPointerException`, which comes with A6's set (093),
not with my recipes; compare against A6's own a6j1 log before calling it new.

## 11. E9-h1 (08:32-08:36): the routed path draws the card (diagnosis, in page)

- `ET\probe-route.js` (TEST ONLY, never handed over; run in the page after the lobby is up, `ET\stepe9h.ps1`, `OUT\E-a6e2.html`):
  replaces the port's `executeDrawRange(Supplier,RenderTarget,GpuBufferSlice,int,int,boolean)` in GuiRenderer's method table
  with: if the flag is set, `clearDepthTexture(target.getDepthTexture(), 1.0)` (what Mojang's draw() does before the second
  range), then call the 5-argument executeDrawRange (PolyCompose's @WrapMethod -> MixinExtras copy (whole, 095) -> merged
  executeDraw with drawKept).
- Result: 45 routed calls in 5 s, no error. **1 WebGL draw inside each draw() call with `byDraw` 1** (before: 0 with byDraw 1),
  per-frame draws 22-28 (as c6a), and **the OneClient card draws with its Decline/Agree buttons**
  (`OUT\E9-h1-lobby2.png`, `-lobby3.png`) while the kept-mesh mixins are applied (frame/pass 148 -> 286).
- So the cause and the fix direction are confirmed: when mixins change Mojang's executeDraw / 5-argument executeDrawRange of
  GuiRenderer, the port's 6-argument executeDrawRange must go through Mojang's path. The page-level replacement is a test; the
  real form is a recipe at mixin-install time (same logic, only when a mixin changed one of those methods; the port's own
  path stays when none does), plus the beta.84 patch (the port source's draw()/executeDrawRange in U1). Next step after the
  dust port (conductor 08:40). The clear-depth value 1.0 must be checked against the port's `OptionalDouble.of(D)` constant.

## 12. Polytone DustParticleOptions accessor (conductor 08:40, priority; resumed 12:45 after the usage stop)

- E9-i1 (08:39-08:57, `OUT\A2-a6j1.html`, `ET\probe-dust.js`): DustParticleOptions is an engine-table class (`isTable true`,
  not defined, not native), `mixinsTargeting` = Polytone's `DustParticleOptionAccessor` (`@Mutable @Accessor("color")
  setColor(I)V`), its JS definition has **no interfaces and no setColor**, `DustParticleOptions.REDSTONE` is an engine object
  (`{__cls, __e}`), `isInstanceOf(REDSTONE, DustParticleOptionAccessor)` false. So 030's arm pass never added the accessor
  (it is not in the arm log's 33-entry list) and the class was not on the late list either (030 only retried classes that
  are not defined/native/table at arm time).
- State check after the 09:00 stop: `WORK\recipes\030-accessor-ifaces.json` was written, is valid JSON, both p030.py
  replacements are in it (once each); backup of the E4 version (sha DFDD9291) in
  `WORK\recipes-test\030-accessor-ifaces.E4-before-E9.json`.
- 030 now (sha changes; `node --check` of the full replacement OK):
  1. after the arm pass, every target that has an `@Accessor`/`@Invoker` interface mixin it does not carry yet goes to the
     retry set, also when its class cannot be resolved at arm time (logged `[mods] accessor interfaces still missing after
     the arm pass, retried later: ...`); the 2-s retry keeps a class there until every accessor interface is on it;
  2. a second watch re-checks every accessor target every 10 s for 30 min and re-adds a missing accessor interface and its
     methods with the same `__one` pass (logged once per class: `Mixin accessor interface re-added to ... (its definition was
     made or replaced after the arm pass)`), with a cache invalidation. Nothing is switched off; Polytone's own accessor
     interface and `setColor` (written to the class's `color` field through `rt.putField`) are what the cast and call get.
- Build for the multiplayer task: `OUT\E-e9m1.html` = `ET\mk-a6e.py e9m1 --m1` = A6's a6j1 set exactly (071, 093, 094, A2
  ports, C6 scoped ports, D relocations) with only 030 replaced by my live `WORK\recipes\030-accessor-ifaces.json`
  (reapply exact x1). **Not run yet**: JJ's 12:45 rule (no browser tests while he is online). Queued tests: dust probe on
  E-e9m1 (`ET\probe-dust.js`: expect interfaces incl. DustParticleOptionAccessor, `instanceOf true`, setColor present) and
  then M1's stay. Risk: whether `rt.putField` on an engine object writes the engine field; the dust probe should also call
  `setColor` and read `getColor()` back (to add when tests resume).

## 13. The card hook point, written from code (12:55-13:20; no browser runs, JJ's rule)

- Port facts (javap, `webcraft-C\engine-classes\port\...\GuiRenderer.class` vs Mojang's `webcraft-A\engine-all`): the port's
  draw() calls `executeDrawRange(...,int,int,boolean)` twice; that method opens its pass with
  `OptionalDouble.of(0.0)` (depth clear) when the flag is set, else `empty()`, and draws each Draw inline. Mojang's draw()
  calls the 5-argument executeDrawRange and before the second range calls `clearDepthTexture(depth, 0.0)`; its
  executeDrawRange calls executeDraw per Draw. (h1 cleared with 1.0; the recipe uses 0.0 as both the port and Mojang do.)
- **Recipe 096** `WORK\recipes\096-guirenderer-port-range-through-mixins.json` (source `ET\hook-guirenderer-range.js`, builder
  `ET\mkrecipe-096.py`, `node --check` OK, anchor = the mixin arm call, same as 030/033, exact x1): only when the engine's
  mixin lists (whole / bytecodeOnly / unhooked / dormant) name `GuiRenderer.executeDrawRange(...II)V` or
  `GuiRenderer.executeDraw(...)V`, it puts in GuiRenderer's method table, for the port's 6-argument executeDrawRange, a
  function that clears the target's depth to 0.0 when the flag is set and then calls Mojang's executeDrawRange as Mixin
  changed it (PolyCompose's wrap -> per Draw the merged executeDraw with drawKept). Re-checked every 1 s for 10 min (puts it
  back if the table entry is replaced); logs once `[E-096] GuiRenderer.executeDrawRange(...,boolean) of the port goes
  through the mixin-changed executeDrawRange/executeDraw`. With no mixin on those methods nothing changes.
- beta.84: the same code added after `mixins.arm();` in the readable translator, as a third hunk of
  `ET\beta84-patch\E5-hook-points.patch` (`git apply --check` against U1 b6238a8 clean, `node --check` OK).
- Pass build (step 3): `OUT\E-a6e3.html` = `ET\mk-a6e.py a6e3` = A6's a6j1 recipe/port set with 071 -> my 070, my 030 (dust
  retry), 095, 096, my GlDeviceAccessor/RenderTargetFbo ports first, D relocations. All recipes exact x1, syntax check 8
  scripts OK. **Not run** (JJ's rule).

## Queued for when tests resume (in this order)
1. Dust: `ET\probe-dust.js` on `OUT\E-e9m1.html` (expect DustParticleOptionAccessor in interfaces, instanceOf true,
   setColor present; add a setColor/getColor round trip), then the multiplayer task's stay on the same build.
2. Card: `ET\stepe9e.ps1` pointed at `OUT\E-a6e3.html` with `ET\probe-drawcount.js` (expect 1 GL draw inside draw() with
   byDraw 1, `[E-096]` once) and shots; then check NPE kinds against A6's a6j1 log and left-out count; then write
   `ready-kept-meshes.txt`.

## 14. beta.88 engine patch (JJ 13:30: newest is 26.3.3-beta.88, 13d9d33)

- `ET\beta88-patch\E9-hook-points-beta88.patch` (+ `NOTE.md`): the same three hunks (executeDraw hook slot in mixins.txt; the
  095 split-callers rule in planClass; the 096 GuiRenderer port-range routing after mixins.arm()), made against beta.88 in
  my own sparse clone `ET\webcraft-b88` (commit 13d9d339 checked out). `git apply --check` clean, `node --check` OK, not
  built or run. beta.84's GuiRenderer port JSON and mixins.txt are identical in beta.88; the translator moved by ~460-600
  lines, every name the hunks use is present. The beta.70 recipes stay as they are.

## 15. My recipe set, for the beta.88 move (all owned by E unless noted; beta.70 anchors)

| Recipe | Path | What | Built by |
|---|---|---|---|
| 030 | `C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-E\recipes\030-accessor-ifaces.json` | accessor interfaces on early-defined classes; E9: retry/re-check for engine-table classes (Polytone DustParticleOptionAccessor). E4 copy: `webcraft-E\recipes-test\030-accessor-ifaces.E4-before-E9.json`; A2 pins `webcraft-A2\pinned\030-accessor-ifaces.E4-1838.json` | `ET\mkrecipe.py` (source `ET\hook-accessor-ifaces.js` is NOT the live text; the E9 edits were applied to the JSON by `%TEMP%` scripts recorded in sections 12/13: rebuild from the JSON, not the .js) |
| 031 | `...\webcraft-E\recipes\031-jso-null-functor.json` | null functor in the JS bridge | |
| 032 | `...\webcraft-E\recipes\032-engine-mixin-field-inits.json` | field initializers of mixins on engine classes | |
| 033 | `...\webcraft-E\recipes\033-bg-threads-progress.json` | background threads progress while main is blocked | `ET\mkrecipe-033.py` |
| 034 | `...\webcraft-E\recipes\034-early-class-inject-watches.json` | HEAD/TAIL injectors on unhooked early classes via engine watches | `ET\mkrecipe-034.py` |
| 070 | `...\webcraft-E\recipes\070-plugin-mixins-config.json` | config plugins' getMixins() into the Mixin config | `ET\mkrecipe-070.py` |
| 095 | `...\webcraft-E\recipes\095-split-callers-of-changed.json` | split callers of changed no-hook methods run whole | `ET\mkrecipe-095.py` |
| 096 | `...\webcraft-E\recipes\096-guirenderer-port-range-through-mixins.json` | port's GuiRenderer.executeDrawRange(...,Z) through mixin-changed Mojang path | `ET\mkrecipe-096.py` |
| ports | `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\E-tools\ports-e7\E7-GlDeviceAccessor.json`, `E7-RenderTargetFbo.json` | PolyCompose's own 26.3 OpenGL-backend names | `ET\mkport-gldevice.py` |
| engine | `ET\beta88-patch\E9-hook-points-beta88.patch` | the beta.88 form of hook slot + 095 + 096 | |

Not mine, used in my builds: diagnosis-only `ET\070d-*.json` and `webcraft-E\recipes-test\*` are never handed over.
Recipes 030/033/034/096 all anchor at `(V=Nl(ee,{configs:te,side:re,say:ie,mixinCache:B.mixinCache})).arm()` and 095 at
`c.push(j))}}}for(let t of f){var y=p.findIndex(` in the minified beta.70 `js_translator.js`; on beta.88 these minified
names will differ, so each needs a re-anchor (the readable beta.88 hunk locations are in the beta.88 NOTE).

## 16. Runs after tests resumed 15:15 (stopped again by the 15:20 rule; both had already ended)

- E9-k1 (`OUT\E-a6e3.html`, `ET\stepe9k.ps1`): **the card draws** with the kept-mesh mixins applied (`OUT\E9-k1-lobby3.png`);
  1 WebGL draw per GUI draw with byDraw 1; `[E-096]` once; left out 116; no new NPE kinds vs E9-j1. `ready-kept-meshes.txt`
  written next to this file.
- E9-j1 (`OUT\E-e9m1.html`, dust probe): **dust not fixed by the 13:00 030**: DustParticleOptions still has no interfaces;
  030 logged neither "still missing" nor "re-added". Cause read from the code: at arm time Polytone's accessor bytes are not
  readable yet, so my accessor test was false and the class never entered the re-check set. 16:00 fix in 030 (`node --check`
  OK): every class with any mixin is re-checked every 10 s for 30 min, the accessor test is cached only once the bytes are
  readable. Rebuilt: `OUT\E-e9m2.html` (a6j1 set + this 030, for the multiplayer task) and `OUT\E-a6e4.html` (card set +
  this 030). Neither run: browser tests are off since 15:20; JJ tests them himself.
  What JJ's test should show for dust: no "DustParticleOptions cannot be cast to ...DustParticleOptionAccessor" at world load
  or later, and a console line `[mods] Mixin accessor interface re-added to net/minecraft/core/particles/DustParticleOptions`.
