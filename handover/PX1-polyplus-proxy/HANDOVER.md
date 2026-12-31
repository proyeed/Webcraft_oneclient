# PX1: JJ's own Cloudflare Worker proxy for PolyPlus (item it_28490a9b)

Written 2026-12-28, about 12:05 PM PST. `X` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\PX1-polyplus-proxy`, `H` = `...\webcraft-goal\handover`.
Offline only: JJ is online, so no test browser of any kind was started and InitTest was not run. Nothing was written outside `X`, and nothing went to the Desktop. No other task's recipe or port file was edited. I did not sign up for Cloudflare, log in, or deploy anything, because that needs JJ's own sign-in.

**Short version.**
- **The Worker** (`X\worker\src\index.js`, free plan) does three things for the page. It forwards Polyfrost HTTP with CORS. It opens Polyfrost's WebSocket with the `Authorization` header that the page hands over in its first message. It carries MSA1's Microsoft → Xbox → Minecraft sign-in over Webcraft's own relay auth RPC.
- **Security:**
  - fixed host allowlist (any other host is refused with 403);
  - per-deploy key `PX1_KEY` on every request;
  - only the `file://` page (`Origin: null`) may call it;
  - no logging and no storage.
- **Webcraft side:** two recipes (720 translator, 721 vault) and one port (`PX1-CIOEngine-websocket`, which supersedes NET1's). The page uses one configured proxy link that JJ sets without a rebuild, by opening the page once with `#px1=<link>`.
- **PolyPlus code runs unchanged.** PolyPlus's own Ktor client, its WebSockets plugin and PolyConnection all run as on a PC; only Webcraft's networking under them changes.
- **Proved offline** (section 4) against the Worker in local **workerd**, Cloudflare's own runtime: Worker harness, both deliberately broken allowlists caught, PolyPlus's real Ktor client on the JVM, the page natives cut from the built pages, and both pages built.
- **Waits on JJ:** the deploy (`X\SETUP.md`), then a browser test with his real account.

## 1. The Worker (`X\worker\`)

| route | what | key |
|---|---|---|
| `GET /health` | `{"ok":true,"webrtc":false,"name":"PX1 proxy","auth":true}`, what Webcraft's Relays screen pings | no |
| `OPTIONS *` | CORS preflight: `Access-Control-Allow-Origin: null`, methods `GET, POST, OPTIONS`, headers `content-type,x-relay-key` | no |
| `POST /fwd` | MSA1's forward contract (`{method,url,headers,bodyB64}` → `{status,headers,bodyB64}`), CORS reply. Drops hop-by-hop, Cookie, Origin, Referer and the key header. Keeps only content/cache response headers and never returns `Set-Cookie`. Redirects are not followed. 8 MB limit. | `x-relay-key` header |
| `WS /fwd/ws` (subprotocol `msa1-fwd-v1`) | The first text message `{url, headers}` names a `wss://` target. The Worker opens the upstream WebSocket with those headers (`Sec-WebSocket-*`/hop-by-hop dropped) and answers `{"open":true,"status":101}` or `{"open":false,"status":N,"message":<upstream body>}`. After that it pipes frames both ways unchanged. | `?token=` (a browser WebSocket cannot set headers) |
| `WS /socket/` (subprotocol `socket-v1`) | Webcraft's relay auth RPC `{id,path,body}`: `/auth/device/start`, `/auth/device/poll`, `/auth/session`, `/auth/join` (online-mode key exchange with RSA PKCS#1 + Minecraft server hash, and PP2's `raw` join), `/auth/certificates`, `/auth/skin`, `/auth/health`. It is a JS port of MSA1's `msa1auth.py`: same client id `c36a9fb6-...` (WispCraft's, also Webcraft's vault default), same JSON shapes, stateless (the account blob lives in the page's sealed vault). Wisp binary CONNECT is answered CLOSE `0x48`: **no game TCP is carried**. | `?token=` |

Security details:
- **Allowlists.**
  - `FWD_HOSTS` = `plus.polyfrost.org`, `data-v2.polyfrost.org`, `polyfrost.org` (for `/fwd` and `/fwd/ws`).
  - `AUTH_HOSTS` = `login.microsoftonline.com`, `login.live.com`, `user.auth.xboxlive.com`, `xsts.auth.xboxlive.com`, `api.minecraftservices.com`, `sessionserver.mojang.com`, `textures.minecraft.net` (used only by the fixed sign-in URLs in the code, never taken from a request).
  - Every outbound fetch goes through one gate, `upstreamTarget`: https/wss only, port 443 only, no userinfo, the exact host must be on the list.
  - `allowlistProblem()` runs on every request. If a list was edited into something that is not a plain host list (a wildcard, an IP, an empty entry), the Worker answers 500 `allowlist_broken` and serves nothing.
- **Key.** `PX1_KEY` is a wrangler or dashboard secret of at least 24 characters, compared in constant time. If it is missing, the Worker answers 500 `not_configured`; if it is wrong, 401.
- **Origin.** The Origin header must be absent (curl), `null` (the downloaded `file://` page), or listed in `ALLOW_ORIGINS`.
- **No logging or storage.** The code makes no console call and uses no KV, cache or Durable Object. `wrangler.toml` sets `[observability] enabled=false`, because Cloudflare's own logs would record request URLs, and WebSocket URLs carry `?token=`.
- **Free plan.** Nothing in the Worker needs a paid feature: WebSocketPair, outbound fetch and the WebSocket upgrade all run on the free plan. One player's sign-in, forwards and WebSocket stay far below the 100k requests per day.

## 2. Webcraft changes (fold-in onto the b93-32 line)

| file | sha256 | target | entries |
|---|---|---|---|
| `X\recipes\720-PX1-proxy-translator.json` (10,755 B) | `F42FE8D0A9E124D16225413A880859EF3F798B1D7B34E02C4EB806481DD6C641` | `jvm:js_translator.js` | **a** `px1Cfg()` plus the native class **`webcraft/net/BrowserWs`**, inserted before NET1's BrowserFetch (source `X\src\720-browser-ws.js`). **b, c** PP2 363's Polyfrost forward goes to `https://<proxy>/fwd` with `x-relay-key` when a proxy is set; without one it behaves as before. |
| `X\recipes\721-PX1-proxy-vault.json` (3,164 B) | `B8041022E2922B8FAEC95AE698264A446911D95A2E6C14ED1A256C51C328809F` | `inline:webcraft-auth-vault-v1` | **a** `#px1=<link>` on the page URL is stored in localStorage `webcraft.px1.proxy` and removed from the address bar; the key is never printed. **b** When a proxy is set, the vault's relay auth RPC `fi()` goes to `wss://<proxy>/socket/?token=<key>` instead of the selected game relay. **c** The vault's relay-URL trust check accepts that one host (ws:// stays localhost-only). **d** PP2 360's raw session join works with no game relay selected. |
| `X\ports\PX1-CIOEngine-websocket.json` (61,983 B) | `DDC124AD7B9180BE5981F7937B0FA9F9C9B4361C14E864D20CC565C28C312959` (original CIOEngine `CE704878…9E85`, the same as NET1's; ported `47E6CE8A…EC85`, 27,756 B) | PolyPlus `libs/ktor/client/engine/cio/CIOEngine` | `execute` → `px1$execute`. Plain HTTP calls NET1's `net1$execute`; its 8 `net1$` methods are copied in with bytecode text identical to NET1's port (`X\work\mkport.txt`). WebSocket upgrades: `BrowserWs.open(url, Ktor-merged headers)`, then on 101 `HttpResponseData(101, body = RawWebSocketCommon(input, output, masking = true))` over two Ktor ByteChannels, with one pump thread. For any other status: `HttpResponseData(status, body)`, so Ktor itself throws `Handshake exception, expected status code 101 but was 401` and PolyConnection's 401 path runs as on a PC. With no proxy configured or the proxy unreachable: IOException (transient, PolyConnection retries). CIOEngine gets `Runnable` + `run()` → `px1$pump()`, so no new class ships. Sources: `X\src\webcraft\compat\PX1Ws.java`, `X\tools\PX1Port.java` (ASM, BasicVerifier ok on 21 methods, no indy). |

How the bytes flow between Ktor and the browser:
- `BrowserWs.recv()` gives server WebSocket frames built from the browser's messages.
- `BrowserWs.send()` takes Ktor's masked client frames (fragmented or not), unmasks them and sends the payloads.
- A Ktor ping is answered with a pong on this local hop. Ktor's 15 s pinger would otherwise close the session, because a browser WebSocket cannot send pings. The real connections are kept alive by the browser's and the Worker's own WebSocket stacks.
- A client close is passed on as `ws.close(code, reason)` (codes outside 1000 and 3000-4999 become 1000). The browser's close comes back to Ktor as a close frame.

**Fold-in:**
- Add `X\recipes` as the last extra recipe dir. It anchors on PP2 360/363 and NET1 280 text, so it must come after them; at the end of the line is fine.
- Put `X\ports` **first** in `B93_FIRST_PORTS`, before MIX2's ports. `reapply` keeps the first port entry per original class, so this makes it win over NET1's CIOEngine entry. `X\tools\build22px1.py` is SRC3's `build22.py` with only that change, and `X\tools\build.ps1` is B32's script pointing at it.
- Expected build lines: `PX1-720-a/b/c` and `PX1-721-a/b/c/d`, each `exact x1`; ports 646, unchanged (one entry per original). The built translator holds the PX1 port's name and not NET1's.

## 3. How the page proves it is JJ's

The per-deploy key that JJ sets (`wrangler secret put PX1_KEY`, or the dashboard) is part of his private proxy link `https://<worker>/?key=<key>`.
- The page sends it as `x-relay-key` on `/fwd` and as `?token=` on WebSockets. The `?token=` route is Webcraft's existing relay-token mechanism: the vault's socket URL goes through `B()` in `js_net`, which keeps `token=`.
- Wrong or missing key: 401. A foreign web origin: 403 with no CORS header.
- The key is stored only in that browser's localStorage. The Console line says `(key stored, not shown)`.

## 4. What was proved (offline, raw outputs in `X\work\`)

**Local runtime.** `workerd` 2026-12-23 is Cloudflare's runtime, from the npm package `@cloudflare/workerd-windows-64@1.20261223.1`, downloaded with curl into `X\local\package` (no npm or Node needed). `X\local\mkconfig.py` writes the workerd configs. In `real` mode outbound fetch goes to the internet; in `mock` mode it goes to `X\local\mock-upstream.js`, which stands in for Microsoft/Xbox/Minecraft/sessionserver and an echoing Polyfrost WebSocket that checks `Authorization`.

**Worker harness** (`X\local\run-tests.ps1` → `X\local\tworker.mjs`, run with KiroCrew.exe as Node 24; `X\work\tworker-summary.txt`):
- **real: 29 ok, 0 FAIL** (`tworker-real.txt`). The first run, which also requested one Microsoft device code, gave **31/31** (`tworker-real-with-device.txt`).
  - Gate checks: `/health` 200; no or wrong key 401; foreign Origin 403 with no ACAO; preflight 204 with ACAO `null`.
  - `/fwd` refused with 403 `forward_denied` for: example.com, status.polyfrost.org, sessionserver.mojang.com, plain http, port 8443, userinfo, a look-alike host, an IP.
  - WebSocket handshakes with a wrong or missing token are refused; `/fwd/ws` to a host off the list gets `{open:false,403}`.
  - RPC: `/auth/health` 200 contract 2; a non-`/auth/` path 404; unknown auth paths 400; `/auth/join` without an account 401 `reauth_required`; Wisp CONNECT → CLOSE `0x48`.
  - **Real Polyfrost:**
    - `/fwd` `tos.json` → 200 with ACAO `null`, ToS version 2, 67,295 bytes, no Set-Cookie;
    - `plus.polyfrost.org/cosmetics` → 200, 105,656 bytes;
    - `POST /account/login` with no Mojang join → 401 `Mojang sessionserver authentication did not suceeed`;
    - `polyfrost.org/rss.xml` → 200;
    - **`/fwd/ws wss://plus.polyfrost.org/websocket`**: without Authorization → 401 `Authorization header was missing`; with `Bearer px1-not-a-real-token` → 401 `Authorization header was invalid`. So the header the page hands over does reach Polyfrost's upgrade.
  - **Real Microsoft:** `/auth/device/start` → 200 with a user code and `https://www.microsoft.com/link`; nobody entered the code. `/auth/device/poll` → `pending`.
- **mock: 35 ok, 0 FAIL** (`tworker-mock.txt`), covering the whole sign-in and WebSocket path with no account:
  - device start; poll pending, then ok → MS token → XBL → XSTS → `login_with_xbox` → profile → account blob v1;
  - `/auth/session` with a fresh blob and with an expired one (refresh_token grant, rotated blob);
  - raw join ok, wrong profile 403, malformed id 400;
  - **online-mode `/auth/join`**: the RSA PKCS#1 secret and verify token decrypt with Node's private key, and the server hash equals Node's;
  - certificates; skin PNG;
  - `/fwd` POST: Authorization and body pass, Cookie dropped, Set-Cookie not returned;
  - `/fwd/ws` with the right token: 101, text and binary piped both ways.
- **Broken allowlists are caught:**
  - mutant A (`"*"` added to `FWD_HOSTS`): exit 1, first failure `FAIL GET /health 200 without key` (the Worker refuses to serve with 500 `allowlist_broken`).
  - mutant B (`"example.com"` added): exit 1, first failure `FAIL /fwd host off the list (https://example.com/) -> 403 forward_denied`.

**PolyPlus's own Ktor on the JVM** (`X\tools\build-and-test.ps1`): the ported CIOEngine first on the class path, and the `BrowserWs` JVM double (`X\test\jvm\webcraft\net\BrowserWs.java`, same byte contract as the JS native) talking to the Worker in workerd.
- `jvm-px1-mock.txt` **7/7**:
  - the first message carries Ktor's Authorization;
  - the server's first text frame is received;
  - Ktor's text and binary frames go out and the echoes come back;
  - the session survives 1.5 s of Ktor pings every 300 ms;
  - `close()` ends it;
  - a wrong token gives Ktor's own `WebSocketException: Handshake exception, expected status code 101 but was 401`.
- `jvm-px1-real.txt` **2/2**: real Polyfrost refuses a junk token through the proxy with that same Ktor exception; with no proxy configured, the IOException carries the reason.
- `jvm-net1test-on-px1-port.txt`: NET1's own HTTP test on the PX1-ported engine gives the same results as NET1 (tos.json 200, 67,289 chars; status 200; login 400).

**Page natives** (`X\tools\run-t720.ps1` → `X\tools\t720.mjs`): the 720/721 code is cut from the patched b93-32 members **and from both built pages**, and run with Node's real WebSocket and fetch against the Worker. **26/26 on each of the 4** (`X\work\t720-b32L|b32P|builtL|builtP.txt`):
- `px1Cfg` (translator) and `px1Socket` (vault) agree on 8 link cases (https ok, http only for 127.0.0.1/localhost, short key, path, `javascript:` and empty refused);
- the `#px1=` ingest stores the link, cleans the address bar, and does not print the key;
- no proxy → state -1 with the reason; `ia()` runs first;
- through the mock Worker: 101 and a Console line without the key; an unmasked server text frame; masked text echo; a fragmented message split over two `send()` calls; a 70,000-byte binary frame (64-bit length); ping → local pong; close 1000 round trip; upstream refusal 401 with its message; wrong key refused;
- 363 + 720 forward: PolyPlus POST through `/fwd` with Authorization and body; a CORS-open host still uses the plain fetch; **real ToS document through the Worker → 200, version 2**.

**Build** (`X\tools\build.ps1`, output in `X\build`, logs `X\logs\build-{lithium,plain}.log`):

| | b93-32 + PX1, Lithium | b93-32 + PX1, plain |
|---|---|---|
| file | `X\build\webcraft-v31-preview-b93-32-px1-lithium.html` (134,748,808 B) | `X\build\webcraft-v31-preview-b93-32-px1.html` (134,748,808 B) |
| sha256 | `21F0792CBC1A4132DC1F9B397C646A6CBCC5FA6F7D3DA657B6F940AB0EE6A29D` | `CFFBE7F61AF6DA273FC19E6B9D98E9877AFCB017BB27D30EDB4BFE333F5BA347` |
| ok / FAIL / skip | **317 / 0 / 1** (b93-32: 310/0/1, plus 7 PX1 entries) | **317 / 0 / 1** |
| PX1 lines | `PX1-720-a/b/c` and `PX1-721-a/b/c/d`, all `exact x1` | same |
| ports | 646; built translator has the PX1 port's name x1 and NET1's x0 (`X\tools\chkport.py`) | same |
| syntax | `syntax check: ok 11 scripts`; `node --check` exit 0 on the built translator and vault | same |

## 5. Waits on JJ, and what a tester should check afterwards

1. **JJ deploys:** `X\SETUP.md`. Either the dashboard (paste `index.js`, add secret `PX1_KEY`; no install, works on a Chromebook) or `npx wrangler login` / `npx wrangler secret put PX1_KEY` / `npx wrangler deploy` (needs Node.js, which is not installed on this PC). He then opens `/health`, and opens the page once with `#px1=https://<worker>/?key=<key>`.
2. **Browser test** (once tests may run, with JJ's own account; the tester never types JJ's credentials):
   - Console `[PX1] proxy set to https://<worker>/ (key stored, not shown)`.
   - JJ clicks Agree on the lobby ToS card himself.
   - `[PP2] relay forward GET https://data-v2.polyfrost.org/oneclient/tos.json -> HTTP 200` (and `bad-mods.json`, `servers.json`, `plus.polyfrost.org/cosmetics`), with no CORS error.
   - Profile → Microsoft → Link: the code, microsoft.com/link, "Linked as <name>".
   - `[PP2] session join ok`, then PolyPlus's `account/login` → 200.
   - **`[PX1] WebSocket wss://plus.polyfrost.org/websocket -> 101 through the PX1 proxy <host>`**, and no "Reconnecting to PolyPlus" loop.
   - Friends / party list loads.
   - After F5: still linked, and the WebSocket reconnects.
   - The same on the plain page, and on the Chromebook with no relay on the PC.

## 6. Risks, not checked

- **Profile → Link might choose direct mode.** I could not read the engine's Profile/`WebRelayAuth` code, which is compiled into the engine wasm. If Link uses the vault's direct Microsoft mode (`startDirectLink`, CORS-blocked in a normal tab) when no game relay is selected, the RPC redirect in 721b is not reached. SETUP tells JJ to select any relay in that case. If that is not enough, the follow-up is to send the vault's direct-mode fetches `ni()` through `/fwd` with the auth hosts allowed.
- **No real sign-in was done**, so the real Microsoft token → Xbox → Minecraft replies through the Worker were not seen. The mock follows MSA1's shapes; the real device-code start and poll did run.
- **The real Polyfrost WebSocket with a valid token was never opened.** That needs JJ's account. The 401 "invalid" (rather than "missing") answer shows the header arrives.
- **The pump thread polls every 20 ms** while a WebSocket is idle, so latency is at most 20 ms; it is a background fiber and its cost was not measured in a browser. The local pong is described in section 2.
- **The JS native and the Java double carry the same framing code twice.** Both have their own tests, but a browser run is the real check.
- **Tokens in the Worker.** The Worker sees JJ's Microsoft/Minecraft tokens in memory while it forwards them (the vex/MSA1 model), on his own account, and keeps nothing.
- **Client id.** It is WispCraft's public client id, not ours (MSA1 section 7). The `AUTH_FLOW=vex` fallback is in the Worker.
- **Kept for reruns:** `X\local\package` (workerd, 113 MB), `X\work\builtL|builtP` and the `*-px1.js` copies (about 17 MB each).
