# P1: Webcraft v31 preview build for JJ's hand test (item it_2450dc8b)

Built 2026-12-26 12:48 PST. No browser and no Webcraft test was run for this item (JJ is using the PC). Only the build and static checks.

## Output
- `C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview.html`: 132,705,447 bytes, sha256 `1b9a64624a49e56640e35124df7dd5a7634ec6f979e167c6ca4cebe5fcd6e6c1`.
- Plain-words notes for JJ: `C:\Users\JJ\Desktop\Webcraft\v31-preview-WHAT-TO-TEST.txt`.
- Stand-in jar the 140-jar runs load as an extra mod (copy, sha256 2DEB14B3...60BF, the same jar M1/A6 used): `handover\P1-preview\webcraft-awt-standins.jar` (source `C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-A\standins\webcraft-awt-standins.jar`).

## Base: beta.70, not beta.84
- Base = `C:\Users\JJ\Documents\Codex\2026-12-08\con\outputs\D-webcraft-26.3.3-beta.70.html` (D's stock beta.70), auto-update off through D's recipe 020.
- Why not beta.84: a dry run of the same set on the released beta.84 (`outputs\U1-stock-b84-ota.html`) fails 4 recipes: `boot-defer-teavm-load` and `boot-asset-snapshot` (js_boot_main.js, 0 matches), `c2-ctor-wrapop-4` (0 matches) and `A2-plugin-accessors-hold-keptmesh` (fuzzy 4, want 1). Log `build\dry-b84.log`. Also, no 140-jar beta.84 build has drawn the OneClient card yet (U2 hand-over section 4), and every proven result below is on beta.70.

## Build
`python handover\P1-preview\tools\build.py <stock.html> <out.html>` (D's `reapply.py` + `wc.py` copied into `tools\`, NODE = KiroCrew.exe with ELECTRON_RUN_AS_NODE=1). Result: 289 ports, 56 GPU relocations, **95 recipe entries, all `ok`**, syntax check ok on 9 scripts (`build\build-b70.log`). Cache tag `P1preview-bd71e884f0`.

Static checks (`tools\check.py` on the Desktop copy): meta `webcraft-version` = `26.3.3-beta.70`; updater edits present (`updater-no-inplace`, `updater-no-check`, `ota-boot-override-off` all True); translator contains the A6 (`[mods] A6:`), S3 (`_bgS3Served`, `requestIdleCallback`) and S4 (`S4-140`) code.

## Recipe list (apply order = `recipes\NN__*.json`; sources and sha prefixes in `recipes-sources.tsv`)
This is A6's `A2-a6p1` set (`a4-build-c6.py a6p1 --s3`, same files, same order) followed by the S1-S4 speed set as `S1-c6` carries it.

| # | recipe | from | proven in |
|---|---|---|---|
| 01 | 010-v29-hooks-C | webcraft-C | C6 set / A6 a6j1, a6p2 |
| 02 | 020-updater-off | D-beta70 | D (v30) |
| 03-05 | 040-ctor-wrapop, 041-gameconfig-gamedata, 042-gameconfig-game-field | C2 | C6 set |
| 06 | 030-accessor-ifaces (pinned E4-1838, sha DFDD9291) | E / A2 pinned | A2-A6 |
| 07 | 032-engine-mixin-field-inits | E | C7 c7d (Ticking entity fixed), A6 a6j1 |
| 08-11 | A2 040 queue-iterator-remove, 050 narrator-speech, 060 native-nbt-alloc-mixins, **071** plugin-accessors-hold-keptmesh | A2 | A2/A3 (071 = 070 without the card-blanking part) |
| 12-13 | b3-zip-only, 047-c3-zip-engine | C / C3 | C6 set |
| 14 | 080-A2-collections-sequenced | A2 | A2 (Resource Packs screen) |
| 15-17 | 033-bg-threads-progress, 130-S3-bg-fair-least-used-first, 131-S3-bg-idle-time-steps | E pinned / S3 | A6 a6p2: OneConfig save survives reload (ready-oneconfig-persist-140.txt) |
| 18 | 092-A3-connectscreen-native-hooks | A3 | A6 a6j2 join |
| 19 | 094-A6-renderiteminhand-native-hooks | A6 | A6 a6j1/a6j2: in-world frame, pause, Disconnect (ready-join-pause-140.txt) |
| 20 | 093-A4-early-class-mixin-field-inits | A4 | A4 all24 / A6 |
| 21-29 | S1 010, 020, 021, 022, 023, 024, 030, 031, 040 | S1 | S1-S3 timing runs |
| 30-34 | S2 050-moddata-persist, 060-interp-compiled-leaves, 070-lazy-stack-trace, 080-semaphore-blocks, 081-onspinwait-yields | S2 | S2 a14; S4 s4a (C2ME threads WAITING) |
| 35-36 | S3 100-compiled-calls-by-receiver, 110-mixin-reuse-parent-configs | S3 | S3 c1/c2 (ready-compiled-calls-and-parent-reuse.txt) |
| 37 | 140-S4-engine-zipfile-entry-stream | S4 | S4 s4a: 2 resource reloads instead of 3 |

## Ports (`ports\`, folder order; full file list `ports-list.txt`)
1. `1-ports`: A2's live `webcraft-A2\ports` **minus every `A7-*` file** (79 files). That is the folder as A2-a6p1 used it at 07:35 (no non-A7 file there changed after 06:25). It includes A5-EntityCulling (26.3 culling box), A6-PolyPlus/OverlayTweaks/ShakeTweaks GameRenderer and X2 Screencapper.
2-6. `ports-c6\p2, p3, p4, p5, p5b` (Polydium C6 scoped set).
7. `ports-d-nopolydium` (D's v29 ports without the Polydium switch-offs).
GPU relocations: D-beta70 `gpu-relocations.json` (56).

## Left out, and why
- **A7-* ports** (Overflow Animations, PolyBlur, PolyCompose GpuDevice/GlDevice accessors, ColorSaturation, PolyCrosshair, Screencapper HighRes/HideHand, WalksyLib): A7 has not passed a run with them yet, and C8 found A7's PolyBlur ports disconnect at world entry (`CompiledRenderPipeline.isValid` AbstractMethodError) without C8's own unproven BlurPrewarm port.
- **070** (PolyCompose menu-saving / kept-mesh): blanks the OneClient card. 071 is used.
- **E9 095** and the E9 route: E9 says not to hand 095 over alone; the card fix is not done.
- **C7 070 Polytone dust accessor**: applies but does not fix the cast (C7 section 2).
- **C8 BlurPrewarm port, C8/C7 diag probes, A2/A4 diag recipes 097-099, A5 093s, S3 120 (no effect), S2 090 (not in S builds), every probe-*.js.**

## Not proven as a whole
Each part passed in its own run, but this exact combination (A6 a6p1 set + S1/S2/S3-100/110/S4-140) has never been run. The closest runs are A2-a6p1 (a6p2) and S1-c6 (s4a); S1-c6 differs by lacking A6's 094 and the A5/A6 ports. If JJ reports a start-up failure that A2-a6p1 does not have, the S1-S4 recipes (21-37) are the first suspects.

## Known open (from the hand-overs)
- World terrain does not draw (C7/C8); sky/HUD/hand draw.
- ScalableLux `SkyStarLightEngine.tryPropagateSkylight` NPE at world entry: in C7's runs the client froze on "Loading terrain" in 4 of 5 runs (c7d set; A6's a6j1/a6j2 got in).
- Polytone `DustParticleOptionAccessor` cast: M1 m1b5 was disconnected after 7 min 29 s ("The server sent an invalid packet") when the server sent dust particles.
- Start-up at 140 jars: several minutes (S3 4x medians are throttled numbers; unthrottled cold menu about 104-130 s, usable later after the second reload).
- OneConfig setting needs about 10-30 s before a page reload keeps it.
- OneClient server list edit/delete/refresh (A7) not proven.
