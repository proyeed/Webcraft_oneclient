# A4: OneClient v31 screens at 140 jars (item it_d68746ad) - hand-over

## Final status, 2026-12-26 03:58 PST
- **The lobby stays up with all 140 jars** (`ready-lobby-140.txt`). Recipe 093 removes the lithium NPE, and the Polydium task's C6 full-Polydium set (D's 373 v29 Polydium switch-offs dropped) removes the "cannot block on the JS main thread" particle fallback. all23, all24, all25 and all26 have no fallback in either boot. Build: `OUT\A2-all24.html` via `WORK\webcraft-A2\a4-build-c6.py all24`.
- **OneConfig at 140 jars** (`ready-oneconfig-140.txt`): Right Shift on the lobby opens OneConfigUIScreen (all25, all26). It draws (Mods page, sidebar, Screens card), and Settings Off -> On toggles. **Not proven: the setting is Off again after the page reload (all26).** With 6 jars it persists (A3 a3c5). The next step is to check whether OneConfig writes the change before the reload with 140 jars.
- **Join and in-server pause, 6 jars** (`ready-join-pause-6jars.txt`, run a4m9). Relays is set to ws://127.0.0.1:8765/socket/ and the address is localhost:25599 (M1, 03:30). The lobby Play goes in game, and Escape draws the OneClient pause screen with Disconnect. The vanilla Join also logs both handlers and connects. Not done: clicking Disconnect, edit server, and the same at 140 jars.
- 093 statics (the lithium ProfilerMixin first-start NPE) are still open; see `ready-093-field-inits.txt`.
- E 070 stays out of the builds until E7's kept meshes land. With it, all23's UI was blank.
- The card question for the Polydium task: `card-all21-build.txt`.

Earlier status (02:50) follows. Paths: WORK = `C:\Users\JJ\Documents\Codex\2026-12-08\con\work`, OUT = `C:\Users\JJ\Documents\Codex\2026-12-08\con\outputs`. Runs live in `WORK\webcraft-A2\logs\<tag>.*` and `WORK\webcraft-A2\shots\<tag>-*.png`. The previous hand-overs, `handover\A2-oneclient-lobby\` and `handover\A3-oneclient-screens\`, are unchanged.

## 1. The PolyPlus lobby falls back to the vanilla title with 140 jars: two causes, one fixed

Every 140-jar run (all9 ... all21) shows this order: `Lobby reveal: Wave`, then the lobby avatar's tick fails, then `Lobby scene tick failed, returning to the menu [ReportedException: Exception while adding particle]`, then `The lobby can't run, using the vanilla title screen until the next launch`.

### 1a. Lithium vicinityCache null on early-defined Entity: FIXED by recipe 093
- Symptom: `Lobby entity minecraft:player failed during tick [NullPointerException: Cannot invoke updateCache(Entity) on null]`, every tick. The all13 NPE trace shows the chain `VicinityCache.updateCache <- VicinityCacheProvider.getUpdatedVicinityCache <- EntityMixin.lithium$getCollisionShapeBelow <- ... Entity.lithium$CollideMovement`.
- Cause: lithium's `EntityMixin` adds `vicinityCache = new VicinityCache()`. Entity is an early-defined game class, so Mixin's merge of the field initializer into the constructor never runs there.
- Fix: recipe 093, `WORK\webcraft-A2\recipes\093-A4-early-class-mixin-field-inits.json`. See `ready-093-field-inits.txt` for what it does, its order and its evidence. With 093 the NPE is gone in all22 and a4d1-a4d6 (140 jars). Per the 00:40 ruling, the world-loading task uses this 093.
- Statics: a version that also merges mixin static fields and `<clinit>` (`tools\make_093_statics.py`) fixed a first-start NPE on 6 jars + lithium (a4l3). With 140 jars, though, the modded start failed (a4d5, "modded game failed; recovering"), so that part is out of 093 again. It is still open.

### 1b. "cannot block on the JS main thread" while adding minecraft:white_ash: OPEN
- I found it with test-only tracers (`WORK\webcraft-A2\recipes-diag\097`, `098` and `099`; never in a real build). a4d4 dumped the crash report:
  - `Description: Exception while adding particle`
  - `java.lang.IllegalStateException: cannot block on the JS main thread`
  - `-- Particle being added -- ID: minecraft:white_ash`, Position 3066.89,78.30,1684.22
  - The report also has a "Dynamic Lighting" section (lambdynamiclights) and a "Debugify recovered" section.
- The message comes from Webcraft's `TCompletableFuture.drainOrFail` (beta.84 source `webcraft-U1-src\target_teavm_263\...\TCompletableFuture.java` line 100). Something joins or gets a CompletableFuture that cannot finish on the browser's single thread.
- a4d6 chain: `fiber=null nativeDepth=0 frames: LobbyScene.abandon < LobbyScene.onClientTick < Minecraft.handler$ghp000$polyplus$tickLobby`. So it runs on the main thread inside the normal client tick. The crash header names the thread "ModMenu/Update Checker/Fabric Loader", but the main thread object only carries that name.
- An 18-jar subset (`a-pp6-part.json`) did not reproduce it after 60 s: the 6 base jars + lithium + modmenu, lambdynamiclights, particle_core, overflowparticles, overflowanimations, polytone, continuity, polyweather, fzzy_config, cloth-config and architectury. So the joiner is another jar; Polydium and ScalableLux are the leading suspects (both touch particle light). Run a4d7 adds a watch on mod-code `CompletableFuture.join/get` of unfinished futures to name the caller.

## 2. OneConfig at 140 jars
OneConfig's own `openFromKeybind` opens only with no screen and a level loaded, or on TitleScreen in dev mode; on the OneClient lobby, PolyPlus opens it (A3 finding). While 1b keeps the lobby down, the next route is the vanilla title's Mods..., search "OneConfig", then Configure... (steps `WORK\webcraft-A2\steps-all23a.json` / `all23b.json`, with a reload).

## Build (A4)
Stock `OUT\D-webcraft-26.3.3-beta.70.html` with:
- recipes: D 010, D 020, E 030 (pinned E4), E 032, A2 040/050/060, A2 071 (kept, per the 01:29 and 02:12 rulings), E 070 (`webcraft-E\recipes\070-plugin-mixins-config.json`, from a4d6 on), A2 080, A3 092, A4 093;
- ports: `WORK\webcraft-A2\ports-b5pre`, `handover\C4-polydium-card\ports` (before D's), D ports, `WORK\webcraft-A2\ports`;
- stand-in jar: `WORK\webcraft-A\standins\webcraft-awt-standins.jar`.

My recipe 070 (`WORK\webcraft-A2\recipes\070-A2-plugin-mixins-targeting.json`) was changed at 00:45 to forward all plugin mixins. Since the 01:29 ruling 070 belongs to the world-loading task (E6 `ready-070.txt`), and that E version is the one in the build. In a4d1, my all-plugin 070 without the kept-mesh hooks left probe-kept at frame 0 / pass 0 and the card blank, so 071 stays until E7's `ready-kept-meshes.txt` appears.

## Runs
| Run | Setup | Result |
|---|---|---|
| a4l1 | 6 jars + lithium, 093 v1 + E 032 | 093 registered 83 client and 39 server initializers (Entity<-EntityMixin among them). The lobby stays up. The first start failed with an NPE (`get()I`, lithium ProfilerMixin static); Webcraft's retry got past it. |
| all22 | 140 jars, 093 v2, C4 ports | No updateCache NPE; the particle fallback is still there. Stopped at 00:43 by the memory ruling. |
| a4d1 | 140, my all-plugin 070 + diag | Card blank, probe-kept frame 0 / pass 0. |
| a4d2-a4d4 | 140, 071 + diag | a4d4 crash-report dump: white_ash, "cannot block on the JS main thread". |
| a4l2 | 6 + lithium + modmenu | Lobby up. |
| a4l3 | 6 + lithium, 093 with statics | No first-start NPE; lobby up. |
| a4p1 | 18-jar particle/light subset | Lobby up after 60 s (1b not reproduced). |
| a4d5 | 140, 093 with statics | The modded start failed; the statics part was removed. |
| a4d6 | 140, E 070 + 071 + 093 v2 + diag | E-070 forwarded PolyCompose's 18 plugin mixins. The fallback is the same; the chain is on the main thread (see 1b). |
| a4d7 | as a4d6 + join watch | running |

## 3. The card (the Polydium task owns it)
`card-all21-build.txt` in this folder lists what all21 shipped.

## 4. Join, in-server pause, Disconnect
Waiting on the multiplayer task's protocol fix (A3 ruling, 23:46). Steps are ready: `WORK\webcraft-A2\steps-m2.json` (lobby) and `steps-m6b.json` (vanilla path).
