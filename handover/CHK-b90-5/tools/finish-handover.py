"""Fill the placeholders of LO1 HANDOVER.md from table.md and the texts below."""
from pathlib import Path
L = Path(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\LO1-leftout-mixins')
h = (L / 'HANDOVER.md').read_text(encoding='utf-8')
RESULT = r"""## Result

- **Files (Desktop, new; b90-1..b90-4 untouched):**
  - `C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b90-5.html` (134,778,560 bytes, sha256 `3168D6E11CFB5AEF...`): 144 recipes, 595 ports, `syntax check: ok 9 scripts`, build log `L\p6\build.log`. **Ran in lo6 (140 jars + stand-ins): pass.**
  - `C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b90-5-lithium.html` (134,779,964 bytes, sha256 `ABE6B18D041CBCC3...`): same + E10's 097 (145 recipes), log `L\p6L\build.log`. Not run in a browser.
  - Notes for JJ: `C:\Users\JJ\Desktop\Webcraft\v31-preview-b90-5-WHAT-TO-TEST.txt`.
  - Fallback (pre-R010 b90-5 that passed lo5): `L\p5\webcraft-v31-preview-b90-5.html`, `L\p5L\webcraft-v31-preview-b90-5-lithium.html`.
- **b90-4 -> b90-5 (non-C2ME, non-refused):** left out 14 -> 3, mixins with pruned injectors 22 -> 11. Every one of the remaining 14 is listed below
  with its reason: 6 jobs 26.3 now does itself (code evidence), 4 whose handlers already run by recipes 092/094 (log evidence), 2 compat hooks for
  mods not in the pack (Bobby, Cirrus), 2 compat hooks for refused mods (Iris, Sodium; out of scope).
- Records: PolyCompose, PolyPlus and ModernFix went from `partial` (b90-4) to `active`; non-active now only nbtac (Realms, allowed), polydium
  (the 3 + pruned rows below), and the four refused mods.
- In-world / singleplayer handlers (IntegratedServer, CreateWorldScreen, NBTac suggestions) applied but were not exercised: no run entered a world.

## Three open decisions for the conductor

1. **Polydium jobs that 26.3 already does (rows 2, 3, 4, 23, 24, 25).** Their 26.2 targets are gone because 26.3 contains the fix itself
   (javap of beta.90's engine in the table). A port that only makes them apply would be a no-op, which the rule forbids, so they stay "left out" /
   "Pruned". Recommendation: accept them as "job 26.3 already does" under done-criterion 2 (listed with the code). Alternative: a Webcraft recipe
   that logs these six as "superseded by 26.3: <reason>" instead of "left out/Pruned", so the log is clean without touching Polydium.
2. **The four "Pruned" lines whose handlers run natively (rows 15-18: Overlay Tweaks keepHand, Shake Tweaks x2, PolyPlus hideLobbyHand,
   PolyPlus MixinConnectScreen x3).** A6/A3's design: the original injectors are retargeted to `webcraft$notInBrowser` and recipes 094/092 run
   the same handlers on Webcraft's native `GameRenderer.renderItemInHand` / `ConnectScreen.startConnecting` (log lines `[mods] A6: ...`,
   `[mods] A3: ...` list every handler). The "Pruned" line is the retargeted copy, not a lost hook. Recommendation: accept; optional follow-up:
   make the pruner print "runs natively through recipe 092/094" for injectors whose handler a recipe attaches.
3. **Compat hooks for mods absent from the pack (rows 26, 27: Polydium's Bobby fog, Cirrus sky).** They are `@MixinSquared` handlers on
   Bobby/Cirrus classes; neither jar is in the 140 (`input_mods` has no bobby/cirrus file), so they prune exactly as on a desktop without those
   mods. Recommendation: accept as "never runs" (mod not installed). Iris/Sodium compat hooks (rows 28, 29) are out of scope (refused mods).
   Also decided by the conductor and done: MixinVulkanDeferPipelineDestroy kept on VulkanDevice (row 8: its `close` injector's call site exists
   only there; deferral goes through 26.3 `VulkanRenderPipeline.close()`, which returns early when already closed).
"""
RUNS = r"""## Browser runs (140 jars + `handover\P1-preview\webcraft-awt-standins.jar`, clean profile, harness `L\tools\p4go.py`)

Steps for all: lobby probe, records, Agree (499,418), Skip setup (142,547), Skip tour (574,646), Right Shift, Escape, (lo5b on) 30 s, F5, lobby,
Got it (590,547), Right Shift. Exact argv: `L\logs\<tag>.cmd.json`. Left-out lists: `L\logs\<tag>.leftout.txt` next to b90-4's
`handover\CHK-b90-4\logs\chk1.leftout.txt`.

| run | build | result | left out (all / non-C2ME) | pruned mixins |
|---|---|---|---|---|
| chk1 (CHK) | b90-4 | pass | 30 / 14 | 22 |
| lo5a | `L\p5\b90-5a.html` (+ C6 final, A7 GpuDeviceAccessor) | lobby 278 s, OneConfig | 27 / 11 | 19 |
| lo5b | `L\p5\b90-5b.html` (+ sa-sp, sa-rf, Ixeris filter) | lobby 283 s, OneConfig before/after F5 | 25 / 9 | 18 |
| lo5c | `L\p5\b90-5c.html` (+ sa-vk1/2, sa-nb) | lobby 293 s, OneConfig before/after F5 | 20 / 4 | 12 |
| lo5 | `L\p5\webcraft-v31-preview-b90-5.html` (+ sa-vk3) | lobby 283 s, OneConfig before/after F5, 0 failed frames | 19 / 3 | 11 |
| **lo6** | **Desktop b90-5** (+ R010) | **lobby 301 s, OneConfig at 337 s and after F5 at 644 s, 0 failed frames, no restart/crash; same lists as lo5; no Ixeris/RSLS/ImmediatelyFast line left out, pruned or filtered; R010 port lines logged (Ixeris core SDL x7, IxerisMixinPlugin, RenderSystemMixin, WindowMixin, RuntimeBackend, RSLS x3, ImmediatelyFast)** | 19 / 3 | 11 |

Records (`probe-records2.js`) b90-4: nbtac, modernfix, polycompose, polydium, polyplus partial; lo5b-lo6: nbtac (Realms), polydium partial only.
Same 20 classes log "Mixins into X fit Mojang's bodies, not the port's" in chk1 and lo5c (no new ones from LO1's ports).
"""
C8 = """not folded: C8 had not reported its 140-jar pass when b90-5 was built (6:20 AM). Its beta.90 recipes when it does:
  `100-c8-client-bg-pump.json`, `101-c8-c2me-fullupdate-dispatch.b90.json`, `102-c8-s5-160-class-map.b90.json` (apply after 160) + its b90 ports
  (`scratch-c8\\b90-ports`). Fold: copy the recipes into `L\\recipes6` / `L\\recipes6L`, ports into a new `L\\ports\\01-c8`, rebuild with build5.py.
  Note for C8 about its `.for is not iterable` frame error: `L\\TO-C8.md` (LO1's NBTac port is not on that path and is not in b90-4)."""
R010 = """**folded** (passed 6:05 AM): `R010\\recipe\\01__010-v29-hooks-C.R010.json` replaces recipe 010 (it contains LO1's MinecraftMixin edit and drops
  no mixin at all), `R010\\recipe\\10__060-A2-native-nbt-alloc-mixins.R010-anchor.json` replaces 060 (applied exact x1),
  `R010\\recipe\\R010-201-mixinphase-mathutil-pot.json` added as `55__R010-201-...` (exact x1); its 14 ports in `L\\ports\\00-r010` (first)."""
h = h.replace('@@RESULT@@', RESULT).replace('@@TABLE@@', (L / 'table.md').read_text(encoding='utf-8')).replace('@@RUNS@@', RUNS)
h = h.replace('@@C8@@', C8).replace('@@R010@@', R010)
h = h.replace('| `10-sa-sp` |', '| `00-r010` | R010\'s 14 ports (Ixeris core SDL, plugin, RenderSystem, Window; RSLS) | `handover\\R010-v29-switchoffs\\HANDOVER.md` |\n| `10-sa-sp` |')
assert '@@' not in h
(L / 'HANDOVER.md').write_text(h, encoding='utf-8')
print(len(h.encode('utf-8')))
