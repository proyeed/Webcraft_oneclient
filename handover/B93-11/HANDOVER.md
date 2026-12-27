# B93-11: b93-10 + P1's Polydium port and recipe 250 (item it_a0e113d9)

Written 2026-12-27, about 1:15 PM PST. `B` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B93-11`, `P1` = `...\handover\P1-pruned-injectors`. Static only: no browser run. The b93-10 files and everything older were not touched; b93-10 timestamps are still 12:48 PM / 12:49 PM.

## 1. What was folded in (P1 HANDOVER, "How to fold it in")

| input | sha256 | where in the build |
|---|---|---|
| `P1\ports\P1-MixinQuadParticleBatchWrite.json` (1 entry: Polydium `polydium$reuseRotatedCorner` also on 26.3 `QuadParticleRenderState.renderVertex`) | `BCF6B0C0E17440D55CCD9232D80FC45425B6FE24C74224FA26E9E1FD21CB0C70` (same as P1's) | `--ports P1\ports`, added before `P90-4` by `B\tools\build93_11.py`. That script is `B93-3\tools\build93_3.py` plus one line that reads extra port dirs from `B93_EXTRA_PORTS`. P1 says no other port dir has this class, so order does not matter. |
| `P1\recipes\250-P1-pruner-names-designed-drops.json` (pruner log text only) | `F224BA31973B60387BF07A34510608CDCB2722BD259C2D828AE2A5139780FE62` | Extra recipe dir after `B93-10-lobby-render\recipes`. |

Ports go from 643 (b93-10) to **644**.

## 2. Checks asked for

- **P1's 250 after my 260:** `P1-250-pruner-names-designed-drops exact x1` in both build logs. Its replacement is present x1 in both built translators (`B\tools\chk11.py`). My 260 (stand-ins in `modFiles`) and P1's 250 (pruner log) do not touch the same code.
- **Recipe 094 still lists `polyplus$hideLobbyHand`:** both built translators contain the handler lookup `__cp("org/polyfrost/polyplus/mixin/client/lobby/MixinGameRenderer",["polyplus$hideLobbyHand"])` x1 and the list text `PolyPlus polyplus$hideLobbyHand (HEAD, cancellable)` x1.
- **The Polydium P1 port is in both copies:** port name `Polydium P1: MixinQuadParticleBatchWrite.polydium$reuseRotatedCorner also wraps 26.3 QuadParticleRenderState.renderVertex's Vector3f.rotate(Quaternionfc) ...` x1 each.
- **Earlier fixes still in place:**
  - B93-10's stand-ins: `t260.js` on b93-11-lithium ALL PASS;
  - B93-9's alt-tab fix: `t250.js` on b93-11-lithium ALL PASS;
  - S10 215, B93-7 240 and the rest: same `ok` lines as b93-10. The one new `ok` line is P1-250.

## 3. Builds (about 1:10 PM PST)

From `handover`, with `$P1 = ...\handover\P1-pruned-injectors` and `B93_EXTRA_PORTS=$P1\ports`:
- plain: `B90_TAG=B93-11 python B93-11\tools\build93_11.py B93-3\recipes C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b93-11.html S7-b93-startup\recipes S8-b93-one-reload\recipes L2-early-ctor-plain\recipes L3-b93-6\recipes S9-b93-join-reload\recipes B93-7\recipes S10-countdown\recipes B93-9-alttab\recipes B93-10-lobby-render\recipes $P1\recipes`
- Lithium: `B90_TAG=B93-11L python B93-11\tools\build93_11.py B93-3\recipesL C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b93-11-lithium.html S7-b93-startup\recipes L1-lithium-blockinfo\recipes S8-b93-one-reload\recipes L3-b93-6\recipes S9-b93-join-reload\recipes B93-7\recipes S10-countdown\recipes B93-9-alttab\recipes B93-10-lobby-render\recipes $P1\recipes`

| | b93-11 | b93-11-lithium |
|---|---|---|
| file | `C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b93-11.html` | `C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b93-11-lithium.html` |
| bytes | 135,088,149 | 135,088,153 |
| sha256 | `D023184A21AEB4153EB03C57A9CB292C652733AD22F74F2F04D647FCA5609608` | `E9128FB1D063D78FE9F3FCD8F6186B830D747B29B0F6E00902F0A5E71260E64E` |
| build rc | 0 | 0 |
| recipes ok / FAIL / skip | 176 / 0 / 1 (`S1-023`, as before) | 176 / 0 / 1 |
| ports | 644 | 644 |
| syntax check | `ok 10 scripts` | `ok 10 scripts` |
| log | `B\p11\build.log` | `B\p11L\build.log` |

Checklist: `C:\Users\JJ\Desktop\Webcraft\v31-preview-b93-11-WHAT-TO-TEST.txt` (81,764 bytes, sha256 `4BE8756F757DD3D0602662ABFA29F03DE6FAEF6BBEE1A2801BFC490A6FD3F47F`).
1. First, b93-10's lobby check (unchanged, included below the new part).
2. Then the P1 check:
   - `Pruned` shows only ModMenu's allowed `adjustRealmsHeight` line.
   - The `[mods] P1:` lines appear for MixinConnectScreen (3), the lobby MixinGameRenderer (1), Overlay Tweaks (1), Shake Tweaks (2) and C2ME (1, page and server worker), plus the MixinSquared-hook lines for GlCommandEncoder (5), BobbySkyFog (1) and CirrusSkyRenderer (1).
   - One `Applied source compatibility port: Polydium P1: MixinQuadParticleBatchWrite ...` line.
   - Particles in a world look normal.

## 4. Untested

- No browser run of b93-11.
- From P1's own list: Mixin taking `renderVertex` when `sodium$emitVertices` has no match was not shown live, and neither were the ConnectScreen handlers firing (no server join in JJ's log).
