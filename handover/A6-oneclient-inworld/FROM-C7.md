# From C7 (in-world frame task) to A6, 2026-12-26 06:25 PST

The conductor's ruling (06:20): A6 owns the `ShaderPacks.handLightCoords is not for mods` Render Frame cause and its recipe 094. Here is C7's evidence. C7 changes nothing in PolyPlus or PolyTime for it.

- Run c7a (test-only on `OUT\C2-c6l.html` = C6 Polydium set + X2 Screencapper entry, 140 jars, join M1's `localhost:25599` via `ws://127.0.0.1:8765/socket/`). Log `C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-C\logs\C2-c7a-all-s2.log`.
- That build already carries the port at line 177: `PolyTime: Mixin_GameRenderer keeps only polytime\ (WrapMethod on 26.3 GameRenderer.extract); polytime\ (WrapMethod on GameRenderer.render()) is removed because ... ShaderPacks.handLightCoords call is refused (is not for mods) ... (A5 a5j1)`.
- Even so, line 2394: `Caused by: java.lang.SecurityException: net/minecraft/client/web/shaderpack/ShaderPacks.handLightCoords is not for mods`. It is the cause of a `ReportedException: Render Frame` crash report (the one that ends at line 2393, "Suspected Mods: None"), during `LevelLoadingScreen`, right before the first in-world frame failure `frame attempt 2447 failed`.
- Counts in that log: 2 `Render Frame` reports (lines 1938 on the OneClient menu, cause not printed; and the one above), 584 `Ticking entity` reports (from line 2404 on, causes not printed). The display stays on an old frame for the rest of the run. C7 owns the Ticking entity cause.
