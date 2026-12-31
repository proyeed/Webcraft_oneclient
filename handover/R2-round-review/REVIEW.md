# R2: round-close plan review (b93-32 wait, b93-33s stack, ENG1 engine stage, PX1)

Reviewer: kirocrew-worker (item it_12c5694b), 2026-12-28 from about 12:47 PM PST. Report only: I decided, built, committed and edited nothing outside this folder. No browser, CDP, test Chrome, InitTest or engine build was run (JJ is online).
`H` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover`. Line numbers are `file:line` in the hand-over named.

What I read myself: `H\B33S-b93-33-stage\HANDOVER.md` and its WHAT-TO-TEST draft, `H\S35-cache-tag\HANDOVER.md`, `H\CMP2-warm-weave\HANDOVER.md`, `H\CMP1-startup-compile\HANDOVER.md`, `H\ENG1-engine-patch-stage\HANDOVER.md` + `BUILD.md`, `H\B32-b93-32-build\v31-preview-b93-32-WHAT-TO-TEST.txt`, `H\R1-done-when-review\REVIEW.md`, and parts of FB2/FB3/FB4/FB5/HOOK2/PX1. Three read-only sub-agents summarised FB2-FB5, HOOK2/S32/S33/S34/INJ1 and NET2/PX1 with line numbers; I re-checked the lines I rely on below.

One offline check was run (section 3, I2): S32's `refs.js` on the combined b93-33s Lithium translator. Output: `H\R2-round-review\refs-b33L.txt`.

## 0. Summary

| # | severity | point |
|---|---|---|
| F1 | **high** | Both checklists tell JJ to "clear site data" before the cold start. On a `file://` page that can wipe the storage of every local Webcraft page, including his worlds, settings and the PX1 key. b93-32's checklist, which JJ is about to use, says the same. |
| F2 | **high** | b93-33s stacks 13 inputs, and none of them has run in a browser. The per-fix harness proofs were not rerun on the combined page. No split builds exist for bisecting. |
| F3 | **high** (engine build) | FB5 fix C changes every Mojang-body retry engine-wide. It sets a final field by reflection, which is unproven in the browser JVM, and its failure path is not written down. |
| F4 | medium | S35's safety argument assumes plugin-forced targets are "never cached". CMP2 650 makes that untrue. I found no stale-class path in b93-33s except one: Polydium's `SODIUM_PREFIXED_WRITER` flag is not in the key. |
| F5 | medium | NET2 700 sends every mod's `URLConnection` to the real internet. Off a fiber it uses a sync XHR with no timeout, so it can block the render thread at start-up. |
| F6 | medium | FB4 625 moves the model bake behind the lobby. This is the biggest claimed saving (5-11 s), it is unmeasured, and the PolyPlus 3D lobby may trigger the bake and stall. |
| F7 | medium | The draft checklist expects 0 `fit Mojang's bodies` lines for Lithium no_air_counting and debugify on b93-33s. FB2 says those keep falling back until the engine build. |
| F8 | medium | PX1 721b sends the online-mode `/auth/join` through JJ's Worker whenever a proxy is set. This was tested in mock mode only. |
| F9 | medium | JJ's-rule candidates: FB3 low-memory mode ignores particle_core's config value, and FB3 notes 2 polytone `ModifyConstant`s that stay `require=0` and never apply. |
| F10 | medium | HOOK2 710 now wakes `renderer_api` on every start. The start-up and FPS cost is unmeasured. |
| F11 | low-medium | S35's key leaves out `js_all:js_simd_kernels.js`. That file now runs in the jar-read path that feeds the weave (646a). |
| F12 | low | Smaller items: ENG1 wording, the RLD1 signature, 14 GB of RAM headroom, the checklist's speed wording, Chromebook memory, the PX1 key exposure, and the client-id licence. |

## 1. Flaws and wrong premises

**F1 (high): "clear site data" can delete JJ's data.**
- `H\B33S-b93-33-stage\v31-preview-b93-33-WHAT-TO-TEST-draft.txt:30` and `H\B32-b93-32-build\v31-preview-b93-32-WHAT-TO-TEST.txt:25` both say "clear site data first (empty storage)".
- The pages are opened from disk. In Chrome, `file://` pages share one storage origin. Clearing site data from the preview tab therefore clears IndexedDB and localStorage for every local Webcraft page, the Desktop builds included.
- That storage holds the weave cache, settings, and (I assume; I did not check which store holds them) worlds and the mod set. The done-when bar needs worlds and mods to carry over (done-when item 5). Clearing also removes PX1's stored key (`H\PX1-polyplus-proxy\HANDOVER.md:44,63`) and defeats checklist step 3 (settings kept after F5) for any earlier setup.
- The testers clear storage safely because they use their own `--user-data-dir`. JJ uses his own Chrome profile.
- **Fix before JJ follows b93-32's sheet:** for a cold weave, delete only IndexedDB `minecraft_web263_mxcache` (F12 → Application → IndexedDB; the name is from `S35\HANDOVER.md:8`). For a truly empty start, use a separate Chrome profile. Either way, add a line telling JJ not to clear site data in his normal profile.

**F2 (high): b93-33s is one untested block, and nothing is ready for bisecting.**
- None of the 13 inputs has run in a browser. Each hand-over says it is offline only: CMP1:4, CMP2:4, S35:4, NET2:4, PX1:4, FB2:190-191, FB3:154, FB4:197, HOOK2:105, S32:163, S33:128, INJ1:82.
- B33S reran only HOOK2's suite on the combined pages. The other equality harnesses were not rerun (`B33S\HANDOVER.md:101`).
- R1 already named this pattern (`R1\REVIEW.md` section 4 item 2). It is now 13 inputs on top of b93-30 to b93-32, which were never browser-tested either.
- B33S's own risk line says 600b's speed is a JIT effect on the translator text, and 7 of the new recipes change that text (`B33S\HANDOVER.md:99`).
- **Recommendation:** make three split check builds offline now. They cost about 54 s each with B33S's `build.ps1`, so a failure can be bisected in one round:
  - (a) speed: 620, 633, 645, 646, 650 and S35;
  - (b) mods: 625 + FB4, FB2, FB3, INJ1 and 710;
  - (c) network: 700, 720, 721 and the PX1 port.

**F7 (medium): the draft checklist expects a result this build cannot give.**
- Draft line 66 says `fit Mojang's bodies` for "Lithium no_air_counting / debugify / zfastnoise / SectionCompiler / ParticleGroup / ClientLevel" should show 0 times.
- FB2:17 says ServerLevel and ChunkMap "keep falling back exactly as in b93-32" until the engine build, and that "the Lithium TAIL entry alone changes nothing there". ServerLevel is Lithium no_air_counting's target and ChunkMap is debugify's.
- Only zfastnoise (NoiseBasedChunkGenerator, FB2:13) and FB3's three classes should drop to 0 on b93-33s.
- As written, a correct build would read as a failure.

**F12 (low), smaller premise slips:**
- ENG1 `BUILD.md:5` calls the staged tree a worktree of `webcraft-b88-src`, and `HANDOVER.md:3` names `SRC = webcraft-b93src`. `git worktree list` shows both at `ace3e3b`, the same commit, so this is wording only.
- Draft line 14 promises "Faster start" and line 17 credits the S35 key. S35 itself says it "does not help the recent preview steps" (`S35\HANDOVER.md` section 4), and b93-33s's first start is cold anyway (`B33S\HANDOVER.md:100`). None of the speed claims is measured (section 5). Promising JJ a faster start before anyone has measured one is a premise risk.

## 2. Highest risk to start-up, F5, Settings, join and PolyPlus menus

| fix | what can break | why | severity |
|---|---|---|---|
| FB5 C (engine) | start-up, F5, server worker | It runs before every Mojang-body retry, which covers 37 class/side runs, Minecraft, TitleScreen and ModelManager among them (FB5 section 5). It calls `gatherFrames` and sets the final `ClassInfo.Method.frames` by reflection, which is "not proven offline" (FB5:61, 132). What happens if the reflection throws is not documented. If it throws inside `transform`, every retried class could fail. | high |
| 700 NET2 | start-up, F5 | It covers every mod's http(s), not only OneConfig (NET2:166). Off a fiber it is a sync XHR (NET2:111) with "no timeouts on that path" (NET2:112). A slow host then freezes the render thread. Mods that were offline before now make real calls, and their error paths have never run in Webcraft. | medium |
| 625 + FB4 port | lobby, PolyPlus menus | The bake moves to the first model request or the join. If PolyPlus's 3D lobby meshing calls a model getter, the lobby stalls (FB4:155). `getModel(ExtraModelKey)` returns null until the bake (FB4 section 4). Static reading says no caller reads it earlier, but no run has checked that. | medium |
| 650 CMP2 | F5 / warm starts only | It serves cached bytes for about 270 targets that were woven live before. Static proof only, and the server realm is "not checked" (CMP2:122). See I1. | medium |
| 710 HOOK2 | start-up, lobby FPS | `renderer_api` (Indigo AO, Mesh, `SectionCompiler.compile`) now wakes every start (HOOK2:19). Gizmo wakes are deferred to the frame end (HOOK2 entry e). The FPS cost is "not measured" (HOOK2:105). | medium |
| INJ1 | join, server list | It edits the server-list lambda that PolyPlus's own `MixinOnlineServerEntry` also targets, and PolyPlus was absent from the harness (INJ1:84). The Architectury break hook changes from `CAPTURE_FAILHARD` to `@Local` capture (INJ1:38). | medium |
| 721b PX1 | online-mode join, after a proxy is set | The vault's auth RPC, including `/auth/join` with the RSA key exchange, goes to the Worker in place of the selected game relay (PX1:26, 44). Mock mode only (PX1:86). It has no effect until `#px1=` is set. | medium (F8) |
| 620, 633, 645, 646 | start-up | Pure-function or invariant-backed changes with mutants caught. Low on their own. The risk is the shared translator text (600b JIT, F2). | low |

**Can a stale saved class be served? (S35 + CMP2 650)**
- With S35, b93-33s's tag moves because jvm recipes changed (`wc-c60a5cc986` against b93-32's `wc-e51dac118c`, `B33S\HANDOVER.md` section 2). The first start therefore never reuses b93-32's classes.
- Within b93-33s, 650 only skips calling `preApply`/`postApply` for mixin names that a bytecode walk proved do nothing. It also requires the plugin's served bytes to match by sha256 (CMP2 section 2, steps 1-2). A target stays live if any one of its mixins acts. So the served bytes equal what a live weave would produce, provided the walker is right. The walker agreed with the shipped rule on 763 names, with 0 unsafe and a mutant caught (CMP2 section 3).
- **One open path (I1 below):** Polydium's `SODIUM_PREFIXED_WRITER` flag.
- **One future path (F11):** a change to the kernels file alone.
- I found no other path.

## 3. Interactions the check build could not catch

**I1 (medium): S35's premise vs CMP2 650.**
- S35:29 lists plugin pre/postApply targets as "never cached: always woven live". S35:186 relies on that: a plugin that changes its own woven bytes "is covered (those targets are always woven live)". With 650 in the same build, that premise is false for 368 of 443 targets (CMP2:20).
- 650's own proof makes this safe for the analyzed mixin names. But the per-class cache signature (S35:13-14) holds the mixin list, not the Polydium flag that 650 reads live (CMP2:39).
- Case: a start with the flag true weaves the `startsWith` mixins live (they act) and saves the result. A later start with the flag false treats those mixins as inert and serves the flag-true bytes.
- This is harmless if the flag can only change when the jar set changes, because jar hashes are in the v15 key. Nobody has recorded what sets the flag.
- **Ask:** find the flag's writer in Polydium's bytecode, or put the flag value into 650's per-target decision (for example, keep a target live unless the flag matches the value seen at save time). Until then, note in the CMP2 checklist that the `[CMP2] ... SODIUM_PREFIXED_WRITER=` value must be the same on the cold start and on F5.

**I2 (low, checked): S32 620's invariant with HOOK2 710 in the same translator.**
- 620 assumes the watch maps `tn`/`an` are only ever added to (S32:163). 710 adds watches that remove themselves (HOOK2 entry e).
- I ran `refs.js` on `H\B33S-b93-33-stage\src\b33L\jvm_js_translator.js`. Every name has the same reference kinds as S32's b93-32+620 run (`S32\logs\refs-620.txt`):
  - `tn` and `an`: `call .get` 3, `call .set` 1, `read .size` 1, `WRITE` 1;
  - no `delete`, no `clear`, no escape of the maps.
- The output is `H\R2-round-review\refs-b33L.txt`. 710's removal works on its own state, not on these maps. B33S also reran h710 on this translator: 9 pass, 8 mutants caught (`B33S\HANDOVER.md` section 3). Only the Lithium page was checked; the plain translator differs only in the tag.

**I3 (medium): 625 and 710 both change the dormant-hook rules.**
- FB4's 625 moves a `DORMANT_RULES` key (FB4:127-137). 710 regroups rows and adds wakes (HOOK2 entries a-f). Both anchors match once in the combined build.
- I did not find that h710's mock covers the moved `model_loading`/`web263Reload` row, and FB4's dormant check is a Java copy that "skips `_callSites`" (FB4:197). No single harness has run both changes on one translator.
- **Ask:** run FB4's dormant check and h710 on the b33L translator offline. Both are cheap.

**I4 (medium): CMP2's identity check vs future ports.**
- 650 matches Polydium's plugin by its bytes after port and remap. No b93-33s port touches that plugin: the 9 added ports are listed in `B33S\HANDOVER.md` section 3, and FB3's Polydium entry is `MixinAnimateTickFluid`.
- A later port or remap change to the plugin silently turns 650 off. The page prints a `bytes differ` line, so this is safe but loses the saving. Testers should treat that line as a finding (draft checklist, `[CMP2]` row).

**I5 (low): 700 and 720 had never been built together before B33S.**
- PX1's and NET2's own builds each lacked the other. In B33S both apply `exact x1` (`B33S\HANDOVER.md` section 2). Neither harness was rerun on the combined translator, although both edit the area around NET1's `BrowserFetch`.
- OneConfig's `data-v2` category call still goes through 700, not the proxy, so it stays CORS-blocked even with a proxy set.

**I6 (medium, engine build): FB2 and FB5 must ship together, and the back-out is untested.**
- "Do not ship C alone" (FB5:120). ENG1's control shows C without FB2's ServerLevel gives `failures=1` (ENG1 section 3.3).
- The opposite case, FB2's ServerLevel with the *original* WebMixin, was not run. So a back-out of FB5 alone is untested.
- **Ask:** run that harness case before the engine build, so a browser failure in FB5 can be backed out without losing FB2.

**I7 (low): the engine build resets the weave cache.**
- New `p-engine-mixins`/`p-engine-classes` hashes move the S35 tag on purpose (S35 table). The first ENG1 preview starts cold, and its times are not comparable to b93-33s's F5.
- `boot:6` RLD1 396/397 may need a new signature (ENG1 section 5). BUILD.md check 4 covers this.

**F11 (low-medium): S35's key leaves out the kernels file.**
- S35's table (`S35\HANDOVER.md:37`) says other `js_all` members "never run in the weave". With 646a, `js_all:js_simd_kernels.js` inflates the nested jars whose classes are then woven (CMP1:44).
- This causes no stale class today. DEFLATE has one correct output, and 646b moves the tag in the same build.
- A future recipe that changes only the kernels would keep the tag. If it decodes wrongly, live and cached classes would then disagree in a way that is hard to see.
- **Ask:** add `js_all:js_simd_kernels.js` to S35's keyed list. That is one rule line in `weavetag.classify`.

## 4. Test order (when browser tests are allowed)

Run every timing check as before/after pairs under the same PC load, at least 2 pairs, because a single cold start varies by 5-11 s (R1 item 6). Use a test profile, never JJ's own storage (F1).

1. **b93-32 baseline** (JJ's test, or a tester's): cold, F5, Settings after F5, join localhost:25599 for 5 minutes. Record the cold/F5 lobby times, the `[S14] compile cache hit` count, `[mods] client N ms`, and the Critical/Mixin error set. Everything below is compared with this.
2. **b93-33s Lithium, cold.** Stop at the first failing gate:
   - G1 start-up: lobby reached on WebGPU, no WebGL2 reload, no new Critical/Mixin/transform line against b93-32. `[CMP1]` x2, `[S32]` and `[S33]` once per realm, `[CMP2] ... matched` for 5 plugins per realm. *A new error, or no lobby* → test split build (a) and then (b) (F2). If no split builds exist, the first suspect for a weave error is 650, then 620.
   - G2 lobby: FPS within 10% of b93-32 over 3 minutes, and no stall over 2 s after the lobby appears. *Stall* → back out 625 and the FB4 port together (FB4:191). *FPS drop with no stall* → back out 710.
   - G3 network: count NET2 lines ending `[sync XHR]` during start-up. *Any such line before the lobby with a slower start, or a hang* → back out 700.
3. **F5** on the same page:
   - `[S14]` reused should rise by about 250 against b93-32's F5 (CMP2 section 7).
   - Compare F5's error set with the cold start's. *Any error, missing texture or behaviour that appears only on F5 or later starts* → stale-cache suspect: back out 650 first. If it persists, revert S35 to jvm mode.
   - Check the Polydium flag value on both runs (I1).
4. **Settings after F5:** Options opens, FOV/GUI scale/render distance stay, Right Shift opens OneConfig. *A failure* → it was passing on b93-32, so bisect with split build (b).
5. **Join localhost:25599 for 5 minutes:** break blocks, look at boats and mobs. *A disconnect or `Ticking entity`* in ServerPlayerGameMode or the server list → back out INJ1. *A chunk or unload error* → FB2's mod-side ports. Also check that Architectury's break event fires (INJ1:77).
6. **Plain page:** repeat 2-5.
7. **Only after JJ deploys the Worker:** set `#px1=`. Then check the PolyPlus WebSocket returns 101, and join localhost and one online-mode server with the proxy set and with it unset. *A join that fails only with the proxy set* → back out 721b. *A `Reconnecting` loop* → check the PX1 port and 720.
8. **Speed claims (section 5):** pair runs of b93-32 against split build (a), with the S21 profiler where a hand-over asks for it.
9. **Engine build (JJ offline):** run BUILD.md checks 1-4, then build the next stage with `ports-erd` on ENG1's stock. Browser checks:
   - 0 `fit Mojang's bodies` lines for the 5 classes;
   - no `IllegalAccess`, `ClassInfo` or `NoSuchField` error from WebMixin;
   - every class that b93-33s wove still weaves.

   *A reflection error or a new weave failure* → back out FB5, after the I6 harness case has shown FB2 is safe on its own. *A ClassCastException in EntityRenderDispatcher* → `ports-erd` went onto the wrong stock.

## 5. Claimed savings that were never measured

| claim | source | basis | what is needed |
|---|---|---|---|
| model bake off the lobby path, 5-11 s | FB4:19, 171 | older logs + a DevTools profile | paired lobby times; watch for a lobby stall |
| 650: 2.0-2.7 s per warm start (8-11 s at 4x) | CMP2:21, 104 | per-transform average x count | paired F5 times; `[S14]` count |
| S34 ModJarInspector: most of 1.19-1.27 s | S34:13 | desktop JVM median | profile `extractBlockstatePropertiesRec` after the engine build |
| 620: 0.5-0.9 s in pass 1 | S32:13, 113 | Node micro-benchmark; "under the 5 s run-to-run noise" | profiler pair (S32:142) |
| 633: 0.35-0.4 s | S33:11, 128 | estimate; "inside run-to-run noise" | paired cold starts (S33:133) |
| 645+646: 0.37 s (1.5 s at 4x) | CMP1:14 | Node timings scaled to one profile burst | `Po` self time in a profile (CMP1 section 7) |
| 600b in the new translator | B33S:99 | JIT effect, re-timing owed | S30 harness offline, or a browser pair |
| 710 start-up/FPS cost (a cost, not a saving) | HOOK2:105 | none | lobby FPS pair |

Together the claims add up to about 9-16 s, which is above the noise. Most single items are below it, so they should count only as a group (split build (a)) until each one is paired.

## 6. JJ's rule (nothing switched off, skipped, stubbed or replaced)

- **F9a (medium), FB3 low-memory mode.** "the port's `256` is not a particle_core target, so it stays 256 ... The port also caps `add()` at 1024 in this mode" (FB3, section 3, "How this compares to a PC"). In that mode particle_core's `maxParticlesPerSheet` setting has no effect. That is a mod setting overridden by a port value. Whether Chromebooks enter `minecraft.lowmem`/`web263.lowmemCull` is not stated. **Ask the conductor to rule:** either make the port's 256 a particle_core target, or record it as a Webcraft memory limit with JJ's agreement.
- **F9b (medium), 2 polytone `add()` `ModifyConstant`s** stay `require=0` and dormant (7/9 handlers; FB3:12, 157). They are labelled "pre-existing, HOOK1's area", but no item owns them now. These are mod features that never apply.
- **HOOK2 row 18 (low).** `SimpleModelWrapper.bake` stays parked "as the conductor asked" (HOOK2:19). It is a no-op without a `MeshQuadCollection`, and every non-Indigo trigger still wakes it. The output equals a PC's, so I do not count it as a breach. It is recorded here because it is parked.
- **Not breaches, checked:**
  - INJ1 `@Local` in place of `CAPTURE_FAILHARD` is a rebuild for 26.3 with the same handler body (INJ1:38).
  - S34 skips Webcraft's own scan, not a mod's.
  - PX1 answers Ktor's ping locally because a browser WebSocket cannot send pings; the browser's own keep-alive replaces it (PX1:50). This is the "browser's own version" route.
  - NET2 and PX1 have no fake-data fallback. With no proxy, the result is a real CORS failure and PolyPlus's own offline behaviour.
- **FB2:49:** zfastnoise's own `acquire()` skip lands on the existing bare-`return` `ThreadingDetector.checkAndUnlock` port body. FB2 did not add it, but it is a no-op body in Mojang code that some audit should own (low).

## 7. Other low items

- CMP1's 645 keeps up to 32 MB per realm for the page's life, and 646 adds a brief spike of about 100 MB (CMP1:106-107). That is fine on this PC. On 4 GB Chromebooks it should be checked (R1 item 7).
- PX1 security: it is not an open proxy (allowlist, key compared in constant time). But:
  - the key sits in localStorage, where code in the page can read it (PX1:63);
  - it is in the `#px1=` link in browser history;
  - it travels as `?token=`;
  - there is no rate limit;
  - all of `polyfrost.org` is allowed.
  The client id is WispCraft's, which has no licence file (PX1:145). Whether to accept that is JJ's call. It does not block b93-33s, because nothing happens until JJ deploys.
- ENG1 needs about 14 GB free at link and modlink (BUILD.md table). 15.7 GB was free at 12:46 PM with JJ online, so run it only with no test browser up, as BUILD.md says.

Not checked: any browser behaviour; the plain page with `refs.js`; FB4's dormant check and h710 run together (I3); the source of the Polydium flag (I1); Chrome's exact `file://` storage scope on JJ's Chrome version (F1 follows Chrome's documented behaviour); and Cloudflare's current free-tier limits.
