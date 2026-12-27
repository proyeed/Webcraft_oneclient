# NET1: PolyPlus "Lost connection to PolyPlus: Cannot invoke java/io/Closeable.close()V on null" (item it_c6cca37d)

Written 2026-12-27, about 1:35 PM PST. `N` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\NET1-polyplus-connection`. Code and static checks only: no preview was built, no browser or Chrome was run, and nothing under `C:\Users\JJ\Desktop\Webcraft` was touched. Earlier hand-overs had no PolyPlus network port. P90-4 only noted this NPE and blamed its own test harness for it.

## 1. The failing call

PolyPlus 2.4.1 does all its online HTTP through its bundled, relocated **Ktor 3 client with the CIO engine** (`org.polyfrost.polyplus.libs.ktor.client.engine.cio.CIOEngine`). It does not use HttpURLConnection, java.net.http or OkHttp. The paths that use this engine include:
- `client/legal/LegalDocuments`: `HttpClient(CIO)` with HttpTimeout, `GET https://data-v2.polyfrost.org/oneclient/tos.json`. This is the `[mod:PolyPlus/Legal] Could not fetch the Terms of Service document; trying the cache [...Closeable.close()V on null]` line.
- `client/network/http/*Api`, `PolyAuthorization`: `https://plus.polyfrost.org`, with `POST {api}/account/login?username=..&serverId=..` and `{api}/account/mods`.
- `client/network/websocket/PolyConnection`: Ktor WebSockets on the same client, at `ws(s)://<api host>/websocket`. Its strings include `Lost connection to PolyPlus\u0001 Reconnecting...\u0001` (the toast in JJ's screenshot) and `PolyPlus WebSocket authentication failed (401); refreshing token before retry.` (javap of `PolyConnection*.class`, since Vineflower could not decompile it).
- ModpackDiff, Panorama, NewsFeed, BadMods and cosmetics. In the b93-7 log, `PolyPlus/ModpackDiff` and `PolyPlus/Panorama` fail with the same NPE.

**Cause.** On a PC, CIO opens a `java.nio.channels.SocketChannel` and speaks HTTP/1.1 and TLS itself. A browser page has no sockets. The b93-7 log shows Webcraft's translator soft-stubbing the NIO classes Ktor needs (lines 2738, 2772, 2773):
`[EaglerJvmTranslator] Soft-stubbing unknown class: java/nio/channels/spi/SelectorProvider` (and `AbstractSelector`, `Selector`).
A soft-stubbed method returns null, so the chain in `libs/ktor/network/sockets/ConnectUtilsJvmKt.tcpConnect` runs like this:
1. `openSocketChannelFor(provider, address)` calls `provider.openSocketChannel()`, which returns **null**.
2. Inside `buildOrClose`'s `try`, `Intrinsics.checkNotNull(channel)` throws NPE.
3. The `catch` runs `result$iv.close()` on the same null, which throws **`Cannot invoke java/io/Closeable.close()V on null`**. This second NPE hides the first one.

The stock translator has no `SelectorProvider` or `Selector` natives (0 matches), and its `SocketChannel.connect` throws `ConnectException: Connection refused` (`B8-b93\x93\jvm\js_translator.js` @829947). Webcraft's own `URL.openStream` and `HttpURLConnection` are an "Offline sandbox" (`IOException: Offline sandbox: unreachable remote URL`, or a stub 503). That explains the OneConfig `Offline sandbox` lines in the same log.

## 2. The fix (real port to the browser's fetch)

PolyPlus's Ktor engine now sends each request through the browser's own `fetch()`. Ktor still builds every request: DefaultRequest, ContentNegotiation and JSON, HttpTimeout, the `Authorization: Bearer` header PolyPlus adds, and PolyPlus's own retry and reconnect logic. Only the transport changes. The reconnect loop is not stopped, no state is faked and no error is swallowed: a refused request becomes a normal `IOException` carrying the browser's real error text.

| file | sha256 | what |
|---|---|---|
| `N\recipes\280-NET1-browser-fetch.json` (4,713 B) | `65F974C4992F440827F90B8CA17F30C405FC80CDD1E8EA5510FB6F4C6ABA6BFB` | Target `jvm:js_translator.js`. Adds the native class **`webcraft/net/BrowserFetch`** right after Webcraft's auth-domain guard `function ia(e,t){...}`, in the same scope as the URLConnection and HttpClient natives. `start(method,url,headers,body)` runs **`ia()` first**, so Webcraft's protected auth domains (sessionserver.mojang.com, api.minecraftservices.com, login.live.com and others) stay blocked for mods. It then calls `fetch(url,{method, headers, body, credentials:"omit", redirect:"follow"})` with an AbortController. The other methods are `state/status/headers/body/error/free` and `canBlock()`, which is true only on a background fiber at native depth 0, the same test `Thread.sleep` uses to yield. Only http(s) URLs are allowed. Each request logs one Console line: `[net] NET1 BrowserFetch GET <url without query> -> HTTP 200 (n bytes)`, or `... failed: TypeError: Failed to fetch`. Source: `N\src\browser-fetch-native.js`. It uses only the bound short names `Y W U ia`, plus `binds` for `Y` and `U` in case a later beta renames them. |
| `N\ports\NET1-CIOEngine-browser-fetch.json` (57,558 B) | `221C390CC5D78CCB6C6150029968011ABCD01D58EDFC13C6FEA73DFF31B086D5` (original class `CE7048780E01...9E85`, 18,306 B; ported `AC14D546EA89...4173`, 24,468 B) | One port entry for `org/polyfrost/polyplus/libs/ktor/client/engine/cio/CIOEngine`. `execute(HttpRequestData, Continuation)` changes from 233 instructions to 5, delegating to `net1$execute(this, data, cont)`. The 8 static `net1$*` methods from `N\src\webcraft\compat\NET1Http.java` are copied into CIOEngine by `N\tools\NET1Port.java` (ASM 9.11), so **no new class has to ship in any jar**. The rest of CIOEngine is unchanged. |

What `net1$execute` does:
- **Headers.** It merges headers exactly as Ktor's JVM `mergeHeaders` does: request headers plus content headers, values joined with `,` (`; ` for Cookie), Date-type headers kept one per line, `User-Agent: ktor-client` when none is set, and Content-Type taken from the body. The browser then drops the headers it forbids (User-Agent, Content-Length, Host, Connection, Accept-Encoding) and sets its own.
- **Body.** `ByteArrayContent` (which covers TextContent, so all of PolyPlus's JSON) is sent as bytes. `NoContent` sends no body. Streamed bodies (`ReadChannelContent` / `WriteChannelContent`) throw an IOException that names them (`shortcut:` comment in the code).
- **Waiting.** It waits with `Thread.sleep(4)` until the fetch settles. Ktor runs `execute` on Dispatchers.IO, which is a background fiber in Webcraft, so the browser keeps running meanwhile. It honours HttpTimeout's request timeout (`HttpRequestTimeoutException`) and coroutine cancellation (`job.getCancellationException()`). If it is ever called on the render thread, it throws a clear IOException instead of hanging.
- **Response.** It returns a normal `HttpResponseData`: status, headers (minus Content-Encoding, Content-Length and Transfer-Encoding, because fetch already decoded the body), HTTP/1.1, `ByteReadChannel(bytes)`, and the call's own context from `KtorCallContextElement`. The JVM test caught a ClassCastException when the plain continuation context was used.
- **WebSocket upgrades** (`ClientUpgradeContent` / `ProtocolUpgrade`) throw `IOException: ... the browser WebSocket API cannot send the Authorization header this server requires (it answers 401 'Authorization header was missing')`. This is the server-side limit described in section 4. PolyConnection's own failure, retry and toast path runs unchanged.

## 3. Static check output

All logs are in `N\work\`.
- **ASM** (`net1port.txt`): `CIOEngine: execute 233 insns -> 5; copied 8 net1$ methods; BasicVerifier ok on 18 methods; 18306 -> 24468 bytes`. NET1Http is compiled with `--release 8` (the jar's class version is 52), and there is no invokedynamic in any `net1$` method.
- **PolyPlus's own Ktor client on this PC's JVM, ported engine first on the class path** (`jvm-test-ported.txt`, run by `N\tools\build-and-test.ps1`, with a JVM stand-in for BrowserFetch at `N\test\jvm\webcraft\net\BrowserFetch.java`):
  - `GET tos.json -> status=200 OK content-type=application/json bodyAsText.length=67289`
  - `GET status.polyfrost.org/index.json -> 200`
  - `POST plus.polyfrost.org/account/login?... -> 400 "missing field server_id"`
  - The headers handed to fetch were `Accept`, `User-Agent: ktor-client` and `Content-Type: application/json`.
  - **Control** (`jvm-test-control.txt`): the jar's own socket CIOEngine gives the same statuses, content types and body lengths.
- **Recipe 280** (`mk280.txt`): `exact x1` on the stock beta.93 translator and on the built b93-11 and b93-11-lithium translators (`B93-11\x11`, `x11L`), +3,570 chars, and **`node --check ok`** on all three patched translators. `N\tools\t280.js` evaluates the inserted native with stand-ins for Y, W, U, ia and fetch: **18/18 ok, `t280 ALL PASS`**. It covers pending, then done, then the Java byte[] round trip, POST bytes, HTTP 400 counted as a response and not an error, `TypeError: Failed to fetch` reaching Java as state -1 with the text, ia() refusing sessionserver.mojang.com before any fetch, a non-http URL being refused, and free() aborting a pending fetch.
- **Overlap** (`mkport.txt`): `load_ports: 1 entry`. No other port file under `handover\` has this CIOEngine original. No other recipe names `webcraft/net/BrowserFetch`, and no other recipe anchors on `function ia(e,t)`. Recipe ids 270-272 were already taken by LAG1 and B93-12, which is why this one is 280.

## 4. Server-side limits (evidence: `N\work\server-evidence.txt`, `N\tools\probe-servers.ps1`, curl from this PC, no credentials)

The Webcraft preview is a `file://` page, so its fetch() sends `Origin: null`. The probes give:

| PolyPlus endpoint | answer to a browser origin | effect after this port |
|---|---|---|
| `GET https://data-v2.polyfrost.org/oneclient/tos.json` and `bad-mods.json` | `206`, **no `Access-Control-Allow-Origin`**, for `Origin: null` and for `Origin: https://polyfrost.org` | Chrome blocks the response (CORS). PolyPlus logs `Could not fetch the Terms of Service document; trying the cache [java/io/IOException: Webcraft: browser fetch() failed for GET https://data-v2.polyfrost.org/oneclient/tos.json: TypeError: Failed to fetch ...]`, and Chrome's Console adds its own "blocked by CORS policy: No 'Access-Control-Allow-Origin' header" line. Only Polyfrost can change this, by sending `Access-Control-Allow-Origin: *` on data-v2. |
| `OPTIONS` and `POST https://plus.polyfrost.org/account/login` (the API) | Preflight `200` with `allow-methods`, `allow-headers: authorization,content-type,...` and `allow-credentials: true`, but **no `Access-Control-Allow-Origin`** for `null` or `https://polyfrost.org`. POST answers `400 Failed to deserialize query string: missing field server_id`. | Browser fetch fails the preflight, so every API call (login, friends, party, cosmetics) ends in `TypeError: Failed to fetch`. Polyfrost would have to allow the page's origin. |
| `wss://plus.polyfrost.org/websocket` | `401 Authorization header was missing`. It is also 401 with the token in `?token=`/`?access_token=` and in `Sec-WebSocket-Protocol`, which are the only places a browser WebSocket can carry it. | A browser `WebSocket` cannot send `Authorization`, so the live connection cannot open from any web page. The port fails the upgrade with that reason, and PolyConnection keeps its own retry. |
| Login itself | `PolyAuthorization` does a Mojang session-service join (`authorizeSessionService`, `Mojang rejected this session (offline account or expired token)...`) with the Minecraft access token. | Webcraft runs the offline account `Player` (log: `Captured launch account Player (a01e3843-...)`), and Webcraft's auth guard (`Nn` list: sessionserver.mojang.com, api.minecraftservices.com, login.live.com, ...) blocks mods from those hosts on purpose. A PolyPlus sign-in needs JJ's real Microsoft or Minecraft sign-in **and** a Webcraft decision to let PolyPlus use it. This port does not loosen that guard. |
| `status.polyfrost.org/index.json`, `raw.githubusercontent.com/.../MODPACK_CHANGELOG.md`, `cdn.modrinth.com/...Panorama...zip`, `api.modrinth.com` | `Access-Control-Allow-Origin: *` | **These now really load.** They cover the service status, the modpack changelog, ModpackDiff and the custom panorama download, all of which failed before with the same NPE. |
| `polyfrost.org/rss.xml` (news) | no ACAO | CORS-blocked, the same as data-v2. |

**What JJ will see after the fold-in.** The `Closeable.close()V on null` NPE is gone from every PolyPlus path that uses the Ktor engine. The toast and Legal lines show the real reason instead: `Failed to fetch` (CORS) for Polyfrost's API and data hosts, and the sign-in or WebSocket limit for the live connection. The reconnect loop keeps running as PolyPlus wrote it. The PolyPlus online service (friends, party, chat, cosmetics sync) can only connect from a web page if Polyfrost adds CORS headers for the page's origin and accepts a WebSocket token without the Authorization header, and if JJ signs in with a real account that Webcraft lets PolyPlus use. None of that can be done from this side without faking it.

## 5. How to fold it in (lobby chat, b93-12 / b93-13)

- Recipe: add `N\recipes` as one more extra recipe dir (after `B93-10-lobby-render\recipes` and `$P1\recipes`) in both the plain and Lithium builds. The anchor is in stock code that no other recipe touches, so order does not matter.
- Port: add `N\ports` to `B93_EXTRA_PORTS` (B93-11's `build93_11.py` reads extra port dirs from it). No other dir ports CIOEngine, so order does not matter.
- Expected in the build log: `NET1-280-browser-fetch-native exact x1`, and ports +1. Checks: `node --check` on the built translator, and `python N\tools\mk280.py` (which re-runs t280).
- Console checklist for JJ's test: `[net] NET1 BrowserFetch GET https://status.polyfrost.org/index.json -> HTTP 200`, the panorama zip from cdn.modrinth.com `-> HTTP 200`, the `tos.json ... failed: TypeError: Failed to fetch` line together with Chrome's CORS line, and no `Closeable.close()V on null` anywhere.

## 6. Not done / not checked

- No browser run, so the following were not seen live: Webcraft resolving `webcraft/net/BrowserFetch` from translated mod code, `Thread.sleep` yielding inside Ktor's IO fiber, and Chrome's real CORS behaviour on these hosts. The JVM run used a stand-in for fetch.
- Streamed request bodies (multipart skin or cape uploads, if PolyPlus has any) throw a named IOException (shortcut in `net1$bodyBytes`).
- Other Ktor socket users are not covered: PolyPlus's EOS P2P and voice-chat UDP (`network/p2p/EosVoicechatServerSocket`, `java.net.DatagramSocket`) and the Epic Online Services native SDK. A browser cannot run them, and that would be its own item.
- OneConfig's own `Offline sandbox` downloads (sounds, categories, CrashData) use Webcraft's URLConnection stub. They are not PolyPlus and not this item. The same `BrowserFetch` native could serve them later. `raw.githubusercontent.com` sends ACAO `*`, `data-v2.polyfrost.org` does not.
