# NET2: PolyPlus online service and OneConfig remote data from the page alone (item it_3e18a64b)

Written 2026-12-28, about 11:50 AM PST. `N` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\NET2-polyplus-online`, `H` = `...\webcraft-goal\handover`.
Offline only: JJ is online, so no browser of any kind was started and InitTest was not run. Nothing was written outside `N` and nothing went to the Desktop. No other task's recipe was edited. No feature was switched off, no answer is fixed, and consent is never set by code.

**Short version.**
- The ToS step works. PolyPlus shows its own "Welcome to OneClient: Agree / Decline" card. The user's Agree is saved to `polyplus/privacy.json`, and it is still there after F5. R1's reading of line 1239 was wrong: that line was logged at 41 s, before the user had a chance to click Agree.
- The PolyPlus service still cannot connect from a page. Three server-side or account blocks stand in the way, and none of them can be fixed inside the page without faking something (section 2):
  1. The account is offline ("Player"), so Mojang rejects the session join.
  2. `plus.polyfrost.org` and `data-v2.polyfrost.org` send no `Access-Control-Allow-Origin`, so the browser blocks every API and data call (CORS).
  3. The WebSocket requires an `Authorization` header, which a browser WebSocket cannot send.
- OneConfig's "unreachable" error came from Webcraft's own `URLConnection` stub, which answers "Offline sandbox" or a fixed HTTP 503. It did not come from the network. Recipe 700 sends those calls through the browser's network instead. That fixes OneConfig's `raw.githubusercontent.com` downloads (sounds, CrashData, VanillaHUD), which send `ACAO: *`. OneConfig's `data-v2` file stays CORS-blocked, and it now fails with the real browser reason.

## 1. The ToS step (question 1)

Code (CFR decompile of `polyplus-2.4.1+26.2.jar`, `N\dec\org\polyfrost\polyplus\...`):
- **State.** `privacy/PrivacyConsent` keeps the state UNSET, ACCEPTED or DECLINED in `<gameDir>/polyplus/privacy.json`, together with `terms_version`/`privacy_version`.
  - `allowsOnlineServices()` is true only for ACCEPTED, or for UNSET when the OneClient launcher has already accepted (`LauncherEnvironment.isOneClient()` plus the launcher's terms file).
  - Webcraft is not the OneClient launcher, so `managedByLauncher` is false and the in-game prompt is the PC route a non-OneClient install takes.
- **Prompt.** `client/gui/PolyPlusOnboardingScreenKt` shows the Terms step when `withTerms && PrivacyConsent.needsPrompt()`.
  - Agree calls `PrivacyConsent.accept(doc.version, doc.privacyVersion)` (0/0 when `tos.json` could not be loaded), then `PrivacyEnforcement.syncConfig()` and `apply()`.
  - `apply()` calls `PolyConnection.applyConsent()`, which starts the WebSocket loop, and then logs "Consent granted; bootstrapping PolyPlus online services."
- **Re-prompt.** `needsPrompt()` asks again whenever the published versions from `tos.json` are newer than the accepted ones. If `tos.json` ever becomes reachable, the user is asked again for the real document version, which is what a PC does.

Evidence that the step shows and sticks in Webcraft (`H\T29-b93-29-test\logs\t29L.console.log`, b93-29 Lithium):
- line 1239 at 41.2 s: `PolyPlus WebSocket disabled: the Terms of Service and Privacy Policy were not accepted.` This is `PolyConnection.start()` at mod init, before the lobby exists.
- screenshot `H\T29-b93-29-test\shots\t29L-a0.png`: the "Welcome to ONECLIENT — Agree to the Terms of Service and Privacy Policy to use online features. [Decline] [Agree]" card over the lobby.
- line 6272 at 137.8 s, after the tester clicked Agree (repl step `click:499,418`): `Applying privacy consent: state=ACCEPTED, launcherManaged=false, onlineServices=enabled`, and line 6274: `Consent granted; bootstrapping PolyPlus online services.`
- After F5 (second start at about 823 s) the "WebSocket disabled" line does **not** appear again, and line 8387 at 854.4 s shows PolyPlus going straight to sign-in. The ACCEPTED state was read back from `privacy.json`.

So nothing in Webcraft needs to change for consent, and no recipe touches it. What stops the connection is the next step (section 2).

## 2. Endpoints and what a page can reach (question 2)

Raw headers: `N\work\probe-headers.txt` (made by `N\tools\probe.ps1`, curl.exe from this PC, no credentials, 2026-12-28 10:36 AM PST) and `N\work\probe-ws-bodies.txt`. A downloaded `file://` page sends `Origin: null`.

| PolyPlus call | endpoint | answer to `Origin: null` | from a page |
|---|---|---|---|
| ToS document | `GET https://data-v2.polyfrost.org/oneclient/tos.json` (also `bad-mods.json`, `servers.json`) | `200`, **no `Access-Control-Allow-Origin`**; preflight `OPTIONS` → `403` | blocked (CORS) |
| account login | `POST https://plus.polyfrost.org/account/login?username=..&server_id=..` | preflight `200` with `access-control-allow-methods/headers` and `allow-credentials: true` but **no `Access-Control-Allow-Origin`** (same for `Origin: https://polyfrost.org`); POST body without a join: `Mojang sessionserver authentication did not suceeed` (401) | blocked (CORS) |
| cosmetics, friends, party … | `https://plus.polyfrost.org/...` | `200`, no ACAO | blocked (CORS) |
| live connection | `wss://plus.polyfrost.org/websocket` (`PolyConnection.connectOnce`: `apiUrl` with http→ws, Ktor `webSocket` with an `Authorization: Bearer <token>` request header) | no header: `401 Authorization header was missing`. Bearer junk, or Basic (what a browser sends for `wss://user:pass@`): `401 Authorization header was invalid`. `?token=`, `?authorization=`, `Sec-WebSocket-Protocol`, Cookie: `401 ...was missing` | cannot open: a browser WebSocket cannot send `Authorization` |
| news | `https://polyfrost.org/rss.xml` | `200`, no ACAO | blocked |
| status | `https://status.polyfrost.org/index.json` | `access-control-allow-origin: *` | works (NET1 280) |
| modpack diff, panorama | `api.modrinth.com`, `cdn.modrinth.com` | `Access-Control-Allow-Origin: *` | works (NET1 280) |

Raw excerpt (tos.json, then the login preflight, then the WebSocket):
```
HTTP/1.1 200 OK
Content-Type: application/json; charset=utf-8
Content-Length: 67295
Cache-Control: max-age=600
Server: cloudflare            <- no Access-Control-Allow-Origin
---
OPTIONS https://plus.polyfrost.org/account/login  (Origin: null)
HTTP/1.1 200 OK
access-control-allow-credentials: true
vary: origin, access-control-request-method, access-control-request-headers
access-control-allow-methods: GET,POST,PUT,PATCH,DELETE
access-control-allow-headers: authorization,content-type,x-polyplus-act-as,x-support-client
allow: POST                   <- no Access-Control-Allow-Origin
---
GET https://plus.polyfrost.org/websocket  Upgrade: websocket (no auth)
HTTP/1.1 401 Unauthorized
Content-Type: text/plain; charset=utf-8
body: Authorization header was missing
```

**The sign-in chain.** Even before CORS comes into play, `PolyAuthorization.current()` needs a Mojang session join with a real Minecraft token. T29 runs offline as "Player", so PP3's session service gives the desktop offline answer (line 6279 `[PP3] SessionService.joinServer: not signed in`, line 6280 `Mojang rejected this session ...`). Every later call fails with `SessionRejectedException` (lines 6340-13358). The WebSocket loop never reaches the handshake.

The Microsoft sign-in (MSA1) does not work from a page alone either. Microsoft's device-code endpoint, Xbox Live and `api.minecraftservices.com` send no CORS headers (`H\MSA1-microsoft-login\HANDOVER.md` section 1), and Webcraft's vault trusts only a localhost relay (`isTrustedRelayUrl`). On a Chromebook, then, there is no sign-in, no PolyPlus token, and no WebSocket. That holds even if Polyfrost added CORS.

**Why T29 says "CORS" for everything.** The T29 harness blocks all internet (`tools\p4-run.py` line 180 `--host-resolver-rules=MAP * ~NOTFOUND` and lines 196-198 abort every https request). Its Modrinth failures (line 1782) are the harness, since Modrinth sends `ACAO: *`. For the Polyfrost hosts the curl headers above are the real evidence. The `[PP2] relay forward not reachable at http://127.0.0.1:8766/fwd` lines come from PP2's recipe 363, which tries the localhost forward only while a localhost relay is the *selected* relay. T29 had `ws://127.0.0.1:8765` selected. On a Chromebook with no local relay selected, 363 goes straight to the browser fetch.

### Options for the parts a page cannot reach (JJ's decision; none chosen, none built)

| option | covers | cost and risk |
|---|---|---|
| A. Ask Polyfrost to send `Access-Control-Allow-Origin` (for `null` or `*`) on `plus.` and `data-v2.`, and to accept the WebSocket token another way (query or `Sec-WebSocket-Protocol`) | ToS document, API, WebSocket | Free, but Polyfrost must agree and do it. Sign-in from a Chromebook is still missing. |
| B. JJ's own small proxy on a free host (for example a Cloudflare Worker on JJ's account) that adds CORS and opens the upstream WebSocket with the `Authorization` header | ToS document, API, WebSocket; it could also carry the Microsoft sign-in steps that MSA1's local relay does today | JJ has to sign up and deploy, which is (a) credentials and (d) a hosted service. The proxy sees JJ's PolyPlus and Minecraft tokens; it is his own, so no third party sees them. About a day of work. Webcraft's vault would need to trust that one non-localhost relay URL. |
| C. WispCraft pattern: TLS runs inside the page (epoxy-tls WASM) over a public Wisp WebSocket relay (for example `wss://anura.pro/`, run by Mercury Workshop) | Everything, including the Microsoft sign-in and online-mode servers, with no CORS limit, and the relay sees only encrypted bytes | Third-party relay plus a new WASM dependency; WispCraft has no LICENSE file (MSA1 section 2). A large item of its own. |
| D. A public CORS proxy (corsproxy.io and similar) | HTTP only; **not** the WebSocket header | Third party sees the Bearer tokens and session. Not recommended. |
| E. The mod's own fallback | Legal: cached `polyplus/terms.json`; FeaturedServers: "retaining valid cache"; WebSocket: PolyPlus's own retry and offline toast | That is what runs now. No online features. |

My recommendation, if JJ wants PolyPlus online on Chromebooks: B, because it is the only free option that covers sign-in, API and WebSocket while keeping the tokens with JJ. Try A at the same time, since it costs nothing.

## 3. OneConfig's polyfrost.org data (question 3)

- OneConfig 1.9.5 `utils/v1/NetworkUtils.setupConnection` uses `new URL(url).openConnection()` as an `HttpURLConnection`, then `getInputStream()` (CFR, `N\oc-dec\...\NetworkUtils.java`). It is called from `Multithreading.submit` (ExternalSounds) and `JsonUtils.parseFromUrlAsync` (ThirdPartyModCategories), which are background executors.
- Webcraft's stock translator answers every http(s) `URLConnection.getInputStream`/`URL.openStream` with `throw IOException("Offline sandbox: unreachable remote URL: ...")` (function `ra`). `HttpURLConnection.getResponseCode()` is a fixed `return 503` with message `"Offline"`. No request ever leaves the page. This is the "forced network answer" R1 named.
- T29 shows 8 such URLs (16 lines): 7 on `raw.githubusercontent.com` (OneConfig sounds, `Polyfrost/CrashData/main/crashes.json`, `Polyfrost/VanillaHUD/main/tablist_uuids.json`), which sends `Access-Control-Allow-Origin: *` (probe line 143), so **a direct browser request works**. The 8th is `data-v2.polyfrost.org/oneconfig/third-party-mod-categories.json`, which sends no ACAO, so a direct request is blocked by CORS (the same limit as section 2, with the same options).

## 4. Recipe 700 (for fold-in)

| | |
|---|---|
| file | `N\recipes\700-NET2-urlconnection-browser-net.json` (13,056 bytes) |
| sha256 | `57065562E61895FC513D77628A4458112C5CCFB843FA437988E82ED750AB0784` |
| source | `N\src\700-net2-urlconnection.js` (helper), generator and anchor check `N\tools\mk700.py` |
| target | `jvm:js_translator.js`, 5 entries |

What it does:
- **a.** It inserts the `net2Http` helper before `ra()`. `ra()` now sends http(s) through it instead of throwing "Offline sandbox". This covers `URL.openStream`.
- **b-d.** For http(s), `URLConnection.getInputStream/getOutputStream/getContentLength(Long)/getContentType/getHeaderField` and `HttpURLConnection.getResponseCode/getResponseMessage/getErrorStream/getContentLengthLong` give the real answer. Non-http paths (jar, file, memory) keep the stock code byte for byte.
- **e.** `URL.openStream` is marked `__waits`.

How a request is made:
- **Request.** Method, URL, the request properties (minus the headers a browser sets itself: User-Agent, Host, Content-Length, Cookie, Accept-Encoding and others), and the bytes written to `getOutputStream()` (GET becomes POST, as in the JDK). It uses `credentials:"omit"` and follows redirects.
- **Guard.** Webcraft's auth-domain guard `ia()` runs first, so the protected Mojang and Microsoft hosts stay blocked for mods.
- **Waiting.** On a background fiber, the call uses `fetch()` and waits with the runtime's own yield (`_retryInvoke` + `_bgYieldWait`, then `_bgNotifyObject` when the fetch settles). This is the same mechanism Semaphore and PP2's session join use, so the page keeps running.
  - Anywhere else (render thread, a compiled caller at native depth 1), the call uses a **synchronous XMLHttpRequest**, which blocks that thread as a socket read does on a PC.
  - shortcut: no timeouts on that path, because a page cannot set them on a sync XHR.
- **Answers like the JDK.** Status ≥ 400 throws `FileNotFoundException` (404/410) or `IOException: Server returned HTTP response code: N for URL: ...`. `getErrorStream` returns the body. When connect+read timeouts are set and run out, it throws `SocketTimeoutException: Read timed out`.
  - A refused request throws `IOException: Webcraft: browser request failed for GET <url>: TypeError: Failed to fetch (a browser reports a CORS refusal and a network error the same way)`.
  - `Content-Encoding`/`Content-Length` are dropped from the response headers because the browser has already decoded the body. Without this, OneConfig would wrap a decoded body in a second GZIPInputStream.
- **Console.** One line per request: `[net] NET2 URLConnection GET https://raw.githubusercontent.com/... -> HTTP 200 (n bytes)` (query cut, scrubbed by `lu`), plus ` [sync XHR]` when the sync path was used.

Order: put `N\recipes` after `B32\r600b` on both lines. Its anchors are stock text that no other recipe changes. NET1's `BrowserFetch` and PP2/PP5's edits to it are not touched.

## 5. Build and checks

Builder `H\SRC3-b93-source-190\tools\build22.py` through `N\tools\build.ps1` (B32's script with `;N\recipes` appended, tag `NET2`, output in `N\build`). Logs: `N\logs\build-lithium.log`, `N\logs\build-plain.log`.

| | b93-32 + 700, Lithium | b93-32 + 700, plain |
|---|---|---|
| file | `N\build\webcraft-v31-preview-b93-32-net2-lithium.html` (134,742,531 B) | `N\build\webcraft-v31-preview-b93-32-net2.html` (134,742,535 B) |
| sha256 | `32703B9D564BE27E9058347F26309798F52BFEA45C23AC7CCC63735723CDE09C` | `093168691A63FE98C42D494CEDEC59ECBD6280FB7901CE7BE37F142AD7EA70BE` |
| ok / FAIL / skip | **315 / 0 / 1** (b93-32: 310 / 0 / 1; +5 = the 5 NET2 entries) | **315 / 0 / 1** |
| only skip | `S1-023-remap-scan-indexof` (the known one) | same |
| NET2 lines | `NET2-700-a..e  jvm:js_translator.js  exact x1 renamed {}` (all 5) | same |
| syntax | `syntax check: ok 11 scripts`, exit 0, 67 s | same, exit 0, 65 s |

Further checks:
- `N\tools\mk700.py` (`N\work\mk700.txt`): each anchor occurs exactly once in B32's dumped translators `b32L` and `b32P`, and no "Offline sandbox: unreachable remote URL" text is left.
- `node --check` (KiroCrew.exe with `ELECTRON_RUN_AS_NODE=1`) exits 0 on both patched translators (`N\work\translator-b32{L,P}-700.js`).
- `N\tools\t700.js` cuts the helper out of the **patched** translator and runs it with stand-ins for U/W/ia/fetch/XHR: **39 ok, 0 FAIL, ALL PASS** on both (`N\work\t700-b32L.txt`, `t700-b32P.txt`). It covers:
  - the first call yielding on a background fiber, the retry completing, and the notify;
  - the bytes and headers, including User-Agent and Content-Encoding being dropped;
  - GET becoming POST with the written body;
  - 404 → FileNotFound, 500 → IOException plus the error stream, and the error stream not connecting;
  - a CORS TypeError → IOException with the reason, with null/-1 from the header methods;
  - the sync XHR path (bytes through x-user-defined, status 0 → NetworkError), and native depth 1 → sync with no yield;
  - `ia()` refusing sessionserver before any request, and non-http URLs being refused;
  - the timeout → SocketTimeoutException with the fetch aborted;
  - `openStream` keeping a pending request across the retry, then sending a fresh one on the next call;
  - the `__waits` mark.

## 6. Browser steps for a tester (when tests may run; JJ's own Chrome, normal internet, no local relay)

1. Open `N\build\webcraft-v31-preview-b93-32-net2-lithium.html` with empty storage, and keep DevTools Console logging to a file.
2. In the lobby, the "Welcome to ONECLIENT" card appears. **The tester clicks Agree by hand.** Expect `Applying privacy consent: state=ACCEPTED ... onlineServices=enabled` and `Consent granted; bootstrapping PolyPlus online services.`
3. Expect, with the internet allowed:
   - `[net] NET2 URLConnection GET https://raw.githubusercontent.com/Polyfrost/OneConfig/v1/sounds/... -> HTTP 200` for each OneConfig sound, plus CrashData and VanillaHUD;
   - no `Offline sandbox` line anywhere;
   - `OneConfig/Network ... third-party-mod-categories.json ... TypeError: Failed to fetch`, with Chrome's own CORS line next to it (expected; section 2).
4. Check whether each NET2 line ends in `[sync XHR]`, and count them. Many sync lines during start-up would mean the calls ran on the render thread (risk in section 7). Compare time-to-lobby with b93-32.
5. OneConfig re-runs one resource reload after downloading its sounds on the first start (`ExternalSounds` → `mc.reloadResourcePacks()`, the mod's own behaviour). Note the `Reloading ResourceManager` count on the first start. After F5 it should be 1, because the sounds are now stored.
6. Press F5. The consent card must not come back, and no `WebSocket disabled` line should appear. PolyPlus then logs `Mojang rejected this session (offline account ...)`. That is the expected end state until JJ picks an option in section 2. Nobody should accept on JJ's behalf, edit `privacy.json`, or sign in.
7. Repeat steps 1-3 and 6 on the plain page.

## 7. Needs JJ's decision, risks, not checked

- **JJ:** whether to pursue options A-D in section 2 (B recommended). Until then, PolyPlus's friends, party, chat, cosmetics sync and the WebSocket stay offline on every device, and that is set by Polyfrost's servers and the offline account, not by Webcraft.
- **Risk, start-up speed.** If Webcraft runs OneConfig's `Multithreading` executor inline on the render thread instead of on a fiber, the requests use sync XHR and block the page while they download: 7 small-to-medium files on the first start, about 3 small JSON files on later starts. Not measured (no browser). Step 4 shows it.
- **Risk, first-start reload.** Step 5's extra reload on the first start is real OneConfig behaviour, but it costs time on the first cold start.
- **Wider effect.** Recipe 700 changes every mod's http(s) `URLConnection`/`URL.openStream`, not only OneConfig's. Mods that got "offline" before now really go online, which is PC behaviour. In T29 only OneConfig hit this path. Mod Menu's `Fabric Meta responded with a non-200 status: 503!` (line 1179) probably comes from Webcraft's `java.net.http.HttpClient` stub, which 700 does not change. I did not trace it, and it would be its own item.
- Not checked: any browser run; Chrome's real CORS behaviour for these hosts from a `file://` page (from the headers it is expected to block them); whether the fiber yield works for URLConnection natives called from compiled frames (those take the sync path); `setFixedLengthStreamingMode`/`getHeaderFields()`, which 700 does not add. `N\work\translator-b32*-700.js` (about 17 MB each) are kept for reruns.
