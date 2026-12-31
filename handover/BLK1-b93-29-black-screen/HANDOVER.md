# BLK1: b93-29-lithium black screen in JJ's own Chrome (item it_e27f9d22)

Written 2026-12-28, about 1:45 PM PST. `D` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\BLK1-b93-29-black-screen`, `H` = `...\webcraft-goal\handover`.
Offline only: no test browser, no CDP, no InitTest, JJ's Chrome and profile not touched. JJ's own Console lines had not arrived when this was written, so the ranking comes from the code and earlier runs alone.

**No recipe was written.** None of the causes below is proven yet, and no single code change is clearly right without JJ's lines. Section 4 gives what each fix would be once a cause is confirmed.

## 0. What was checked

- Desktop page `C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b93-29-lithium.html`: sha256 `A8F224220250AA53BDB9A451DC619F35309DD68EEBD85AE1046AA9F0284486AF`. This equals B29's build and T29's tested copy.
- Extracted with `H\B90-beta90\tools\extract.py` to `D\x29L` (js_all, jvm, boot slots, inline). Meta `minecraft-cache-key` = `6bbaf340813e34a771ba33b3b1081f25_042cd679979e2b43_sound`.
- `D\metas.py` lists the cache key of every b93-2x build and every Desktop page. The key differs for every build, b93-20 to b93-33s included.
- Engine source: `H\B93-7\WebMain93.java.txt` and `WebMods93.java.txt` (beta.93), plus `H\ENG1-engine-patch-stage\src\...\WebGpuBackend.java`.
- Helpers: `D\g.py` (regex with context) and `D\at.py` (literal slice).

**How T29's runs differ from JJ's Chrome.** `H\T29-b93-29-test\tools\nocdp.py` and `p4-run.py` use the same `C:\Program Files\Google\Chrome\Application\chrome.exe`, with these differences:
- A fresh `--user-data-dir` with only the 141 seeded jars. That means no old storage, no chrome://flags or settings changes, and no extensions (`--disable-extensions`).
- `--disable-renderer-backgrounding` and `--disable-background-timer-throttling`, so hidden or covered tabs are not slowed down.
- A 1016x780 window. JJ's is about 1332x911 at GUI scale 3, which needs more GPU memory.
- DevTools was closed or attached through CDP only. JJ often has the Console panel open.
- No other tabs.

## 1. Ranked causes

### 1. The page's process ran out of memory or crashed (renderer or GPU process)

- **Code path.** T29's clean runs already peak at about 6.9 GB for the tab's whole process tree and 6.0 GB in the renderer (`peak_tree_MB=6867 peak_renderer_MB=5957`). JJ's Chrome adds three things on top: other tabs, extensions, and an open Console. The open Console keeps every message and stack, 5,800+ lines at start-up plus about 170 mod debug lines per second.
  - A renderer crash shows Chrome's "Aw, Snap!" page, and DevTools disconnects. b93-19 and b93-20 had the same pattern: the screen went black and DevTools closed (CR1).
  - A GPU process crash blacks out every canvas at once.
  - If WebAssembly runs out of memory without killing the tab, `wrapFrameCallback` (WebMain93.java about line 540) catches up to 5 traps in a row. It then prints `FRAME LOOP STOPPED after N consecutive JS/WASM traps` and stops calling requestAnimationFrame, so the canvas stays frozen or black.
  - Only JJ's storage reaches one path that adds memory, the Mixin cache prune (cause 4c).
- **Proof lines:**
  - On the next open of the page, a red button at the bottom left reads `Last session ended without a clean exit at T s · Save its log`.
  - The Console shows `[CR1] previous session ended without a clean exit at T s (last step ...; page ..., JS heap ..., WebAssembly ... MB; last line: "...")`.
  - In the dying session: CR1's memory lines (every 30 s, and at once when the heap passes 80% of its limit), `[26.3-web] frame trap (n/5)`, and `FRAME LOOP STOPPED`.
  - Chrome's "Aw, Snap!" page with an error code such as `Out of Memory`.
- **JJ's check:** close the other tabs and keep DevTools closed, then open the b93-29-lithium page once. If it still goes black, reopen the same page and click the red `Save its log` button. The file goes to Downloads as `webcraft-console-...-previous.log`. Send that file. If the page is not black, opening it with `?crashlog` added to the address also saves the previous session's log.

### 2. WebGPU behaves differently in JJ's Chrome (device lost, adapter, or a held reload)

- **Code path:**
  - The backend choice is printed as `[26.3-web] graphics: WebGPU - <reason>` or `graphics: WebGL2 - <reason>` (WebMain93.java lines 163-167).
  - After every presented frame, `WebGpuBackend.startupHealthy(frames)` checks `healthFlags()`. A lost device gives -1, and so do new WebGPU errors before frame 300 (RLD1 recipe 396). It then calls `reloadWithWebGl(...)`, which prints `[26.3-web] graphics: WebGPU failed after start (<why>); reloading with WebGL2`, sets sessionStorage `minecraft-web.webgpuFailed`, and calls `WebMods.reloadForGpuRecovery`.
  - From then on, `pumpFrame` returns at once whenever `WebMods.isReloading()` is true, so nothing is drawn. The canvas stays black until the page actually reloads.
  - If the reload is held, `Reload.fail` prints `[26.3-web] Reload paused. Keep this tab open. ...` and the canvas stays black. That happens when the save cannot be confirmed, the 6 s deadline passes, or `WebAccountVault.prepareForReload` never calls back.
  - JJ's Chrome is already known to differ here. In his own b93-15 Console log, frames were 1-2 s apart, waiting on the WebGPU frame pacer for the GPU. T29's test Chrome ran 48-57 FPS on the same PC.
  - chrome://flags changes and the "Use graphics acceleration when available" switch are stored in JJ's profile, and the test profiles never have them. If acceleration is off, the probe gets no device, and Webcraft falls to WebGL2 on software rendering (very slow, can look black for minutes).
- **Proof lines:**
  - `[26.3-web] graphics: WebGL2 - WebGPU probe gave no device (...)` or `- navigator.gpu is absent`;
  - `[CR1] WebGPU device lost (reason ...)`, `[CR1] WebGPU uncaptured error #n: ...`, `[webgpu] frame completion failed: ...`, `[RLD1] start-up frame failing with N new WebGPU error(s)`;
  - `[26.3-web] graphics: WebGPU failed after start (...); reloading with WebGL2` with no new page load after it, or `Reload paused`;
  - In the Console, `window.__minecraftWebGpuState` reads something other than `"ready"` (for example `lost: unknown`).
- **JJ's check (nothing is changed):**
  1. Open `chrome://gpu` in a new tab and read the "WebGPU" line under Graphics Feature Status. Hardware accelerated is good; Software only or Disabled points to this cause.
  2. Open `chrome://flags` and see whether any flag shows as changed at the top. Just read it; do not reset anything.
  3. Open the page with `?webgl=1` added to the address. That forces WebGL2 for that one load and stores nothing. If WebGL2 reaches the lobby and WebGPU goes black, the WebGPU path in his Chrome is the cause.

### 3. The tab was hidden or the window covered while loading or in the lobby

- **Code path:**
  - The frame loop is `requestAnimationFrame` (WebMain93.java about lines 540-560), and Chrome stops it while the tab is hidden. On Windows that includes a Chrome window fully covered by another window.
  - The loading steps that run on timers are slowed to once per second in a hidden tab, and to once per minute after 5 minutes hidden. JJ's Chrome has none of the test flags that turn this off.
  - If Chrome takes WebGL away from the background tab (WebGL2 path only), `pumpFrame` stops drawing while `glContextLost` is true. B93-9's guard then reloads the page, which is the red screen restarting at pass 1.
  - T29 never hid its tab and ran with throttling off, so this path was never tested.
- **Proof lines:** `[B93-9] tab hidden (Chrome pauses frames) at T s` and `[B93-9] tab visible again at T s`; `[B93-9] WebGL context lost at T s while the tab was in the background`; `[26.3-web] WebGL2 context lost (background tab / GPU reset); awaiting restore`. The CR1 crash line ends in `, tab was hidden` when the tab was hidden at death.
- **JJ's check:** open the page and keep its tab in front, with the window not covered and not minimized, for the first 3 minutes up to the lobby. Then compare with a start where he switches away. A black screen only after switching away points here.

### 4. Old data in the shared file:// storage

Every Desktop page shares one storage in JJ's Chrome. What this build does with each kind of stored data:

- **4a. Mod list and state.txt (jars turned off).**
  - On every start the translator prints `[B93-7] state.txt turns off N jar(s): ...`, with `| loaded again on this build (...)` and `| still off (turned off in the mod list, or by a failed start on this same build): ...`.
  - A jar that Webcraft turned off itself after a failed start on b93-29 stays off on every later b93-29 start. Webcraft records this under localStorage `minecraft.webmods.b937.autoOff` with this build's cache key.
  - JJ's mod storage may also hold different jar versions or extra copies, while T29 seeded exactly the 141 jars.
  - A turned-off library or a duplicate usually gives the mod errors screen with gray buttons, not black. A frame that throws every time gives `frame attempt N failed`, and after the window limit `FRAME LOOP STOPPED - the client is no longer rendering ... The canvas is frozen from here; reload to recover.` (WebMain93.java about line 870).
  - **Proof:** the `[B93-7] state.txt` line, repeated `frame attempt` lines, and the Mods screen count (141 expected).
  - **Check:** in the Console, `localStorage.getItem("minecraft.webmods.b937.autoOff")` only reads the value. Look for entries ending in `_042cd679979e2b43_sound` (b93-29-lithium's key).
- **4b. Stand-ins jar (STJ1, recipe 430).**
  - The page prints `[STJ1] stand-ins jar in mods storage: <file> is the same as this build's copy`. For an older stored copy it prints `... is older than this build's copy ...: this build's copy is loaded in its place, the stored file is not changed`.
  - With no stand-ins jar in storage, the page adds its own copy, so a missing jar should not happen. If it does happen anyway, `Soft-stubbing unknown class: webcraft/compat/statics/MixinPauseRenderer` appears, followed by a lobby frame failing every frame (`Matrix4f.set ... on null`, B93-10). That is the earlier "lobby frozen" case.
  - **Check:** search the Console for `[STJ1]` and `Soft-stubbing unknown class: webcraft/compat`.
- **4c. Saved caches (mxcache, engine, assets): ruled out as stale data, with one memory path left.**
  - `minecraft_web263_mxcache` keys (`wc-8c7d91b2d9-v15:` / `-v16:`) hash the side, the engine table, class and mixin digests, `rt=` (the full translator and bridge source text plus `__webcraftVersion`), and every jar's name, size and sha256. A v16 entry is ignored when its `runtimeStamp` differs.
  - The engine cache key is `<minecraft-cache-key>:engine2:<tag>`, and the offline asset cache keys start with the cache key. After each write, that cache is pruned down to the current keys.
  - The cache key differs for every build (`D\metas.py`), so b93-28 classes cannot be reused by b93-29. The start-up line `[B93-15] new build opened: kept the Mixin cache ...` is expected.
  - **Memory path only in JJ's storage:** after the weave, `so()` saves the Mixin cache. When the store holds more than 8 keys, it calls `getAll()` and loads every stored cache record into memory at once, only to read their timestamps, then keeps the newest 7.
    - Keys are `wc-...`, so the `^v\d+:(client|server):` prefix test matches nothing and every key counts.
    - T29's fresh profiles held 2 keys and never ran this. JJ's storage, after b93-20 to b93-29 and 2 keys per build, does run it, close to the start's memory peak. This feeds cause 1.
  - **Proof:** `[mods] Could not save Mixin cache: ...`, or a CR1 crash line whose last step is right after the `[mods]` weave timing line.
  - **Check:** open the page with `?nomixincache=1` added to the address. The Mixin cache is then neither read nor saved, so the start is slower, and nothing is deleted. `?nocache=1` does the same for the offline asset cache. If either start reaches the lobby where the plain one goes black, stored caches are involved.
- **4d. Settings.** JJ's render distance 24 and GUI scale come back from options.txt. T29 also set render distance 24 and GUI scale 1, then F5 and a server join, with no black screen, so this is unlikely. A shader pack chosen earlier forces WebGL2 and prints `[26.3-web] graphics: WebGL2 - a shader pack is selected (shader packs need WebGL2)`. **Check:** `localStorage.getItem("minecraft.shaderpack.selected")` reads it without changing it.

### 5. The lobby UI rendering error that T24 saw

- **Code path:** PolyPlus's Compose lobby scene failed about twice a second, because every Java thread got id 2 and kotlinx's queue broke (`Deque is too big.`). After 3 failures in a row without a good frame, the UI closed with `[CHAT] The UI hit a rendering error and had to close`, leaving no lobby UI. FPS1's recipe 440 gives each thread its own id. It is in b93-25 and later (B29's build line includes `FPS1-b93-23-lobby-fps\recipes`), and T25 to T29 counted 0 of these lines.
- **Proof lines:** `Compose scene for PolyPlusLobbyScreen failed and has been discarded`, `failed 3 times without a good frame in between; closing it`, `The UI hit a rendering error`, `Deque is too big.`, `CoroutinesInternalError`.
- **JJ's check:** type `Compose scene` in the Console filter box and read the count. 0 rules it out.

## 2. Steps for JJ, in plain words (one at a time, nothing gets deleted)

1. Close other Chrome tabs. Keep the Console closed. Open `webcraft-v31-preview-b93-29-lithium.html` and leave its tab in front until the lobby (about 2 minutes). Does it go black, and when: during loading, at the lobby, or later?
2. If it went black: reload the same page. A red button at the bottom left says "Last session ended without a clean exit ... Save its log". Click it and send the file it saves to Downloads. That file holds the Console of the black session, so the Console panel does not need to be open.
3. Open `chrome://gpu` and say what the "WebGPU" line says.
4. Open the page again with `?webgl=1` added to the end of the address. Does it reach the lobby?
5. Open the page again with `?nomixincache=1&nocache=1` added. This start is slower. Does it reach the lobby?
6. If it was not black in step 1, do the same start but switch to another tab during loading, and say whether it goes black then.

**Never needed:** clearing site data, deleting mods, worlds or settings, or touching the proxy key. Every step above only reads or adds a one-time address option.

## 3. How to read the answers (for the next chat)

| JJ's result | Cause |
|---|---|
| Red "Last session ended without a clean exit" button, or Aw, Snap | 1 (and 4c if the last step is right after the weave) |
| `?webgl=1` works, plain start goes black; chrome://gpu WebGPU not hardware | 2 |
| Black only after switching tabs or covering the window | 3 |
| `?nomixincache=1&nocache=1` works, plain start goes black | 4c |
| `[B93-7] ... still off` lists a needed mod, or `FRAME LOOP STOPPED` with repeated `frame attempt N failed` | 4a |
| `Compose scene ... failed` count above 0 | 5 |

## 4. Fix direction per cause (not built; write the recipe once a cause is proven)

- **1 / 4c:** in the translator's `so()` (anchor `a.result.filter(function(e){return"string"!=typeof e||!/^v(?:[0-9]|1[0-4]):/.test(e)`), prune by key without loading every record. For example, keep a small `ts` index under its own key and delete the oldest keys from that index, so `getAll()` never runs. Real port, no cache switched off.
- **2:** when `reloadWithWebGl` runs and the page has not reloaded within a few seconds (no world open in the lobby), call `jsReloadPage(recoveryUrl)` directly, and show the `Reload paused` text over the canvas instead of black. This is an engine wasm change, so it goes through ENG1's engine patch stage, not a translator recipe.
- **3:** no fix needed if it only stalls while hidden. If a context loss while hidden causes it, B93-9's reload is the existing path.
- **4a:** the mod is turned back on from the Mods screen. Webcraft's own blame path already skips failures during context loss or a hidden tab (recipe 250).

## 5. Files

- `D\HANDOVER.md` (this file)
- `D\metas.py`: cache keys of all b93 builds and Desktop pages
- `D\g.py`, `D\at.py`: search helpers
- `D\x29L\`: extract of b93-29-lithium (about 20 MB). It can be deleted once this item is closed.

Not checked: any browser run (offline only, by rule), JJ's real storage contents, and the size of one Mixin cache record, so how large the 4c memory spike is was not measured. Risk: until JJ's log arrives, the ranking rests on the code and earlier runs only.
