# MSA1: Microsoft account sign-in for Webcraft beta.93, the WispCraft way (item it_497d3c0a)

Written 2026-12-27, about 3:45 PM PST. `M` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\MSA1-microsoft-login`. Code and offline checks only: no browser was run, nobody signed in, and nothing under `C:\Users\JJ\Desktop\Webcraft` or another chat's folder was changed. M1's relay on 8765 was not touched.

## 1. Summary

- **Webcraft beta.93 already has Microsoft sign-in built in.** The Profile screen has a Microsoft tab with "Link Microsoft Account". Webcraft's sealed account vault (`inline/0.js`, source `minecraft-web-auth-vault.js`) runs the device-code flow, uses the **same client id as WispCraft** (`c36a9fb6-4f2a-41ff-90bd-ae7cc92031eb`), and keeps tokens in its own IndexedDB. In a normal Chrome tab it needs a **relay** for this, because Microsoft's device-code endpoint and the Minecraft services send no CORS headers. Webcraft's README points to its author's relay, [vex](https://github.com/chiikabu/vex). JJ has been "Player" only because no relay with sign-in was set up.
- **What MSA1 adds:**
  - `M\relay\msa1relay.py`, our own local relay on `ws://127.0.0.1:8766/socket/`. It speaks the auth contract Webcraft's vault calls and does the WispCraft sign-in steps from JJ's own PC. It also carries Wisp TCP for online-mode servers, and an allowlisted forward for the PolyPlus item (section 5).
  - Recipe **340** (`jvm:js_bridge.js`). Before it, mods were given the *offline* UUID even after a Microsoft sign-in. With it, they get the signed-in account's real UUID.
- **Checks:**
  - Scratch builds of both b93-15 lines with REAPPLY_TAG_MODE=jvm: **203 ok / 0 FAIL / 1 skip** (the old S1-023), `syntax check: ok 10 scripts`.
  - `t340` ALL PASS on both built bridges.
  - The offline token-flow test passes in full (`ALL PASS`, 33 checks).
  - The real Microsoft endpoint was asked only bad requests.

## 2. How WispCraft does it

Source: [MercuryWorkshop/wispcraft](https://github.com/MercuryWorkshop/wispcraft), commit `64077e47dcb7dac3295cd4c5aa72a2750c5b2a4b`. Copies of the files are in `M\research\wispcraft\` (`src_auth.ts`, `src_connection_epoxy.ts`, `src_consts.ts`, ...). The README says: "A patch for eaglercraft that allows joining regular online mode minecraft servers from the browser, tunneled over wisp. Uses epoxy-tls to log in ...".

**Transport.** Every auth request and the game's TCP connection go through `@mercuryworkshop/epoxy-tls`, a WASM TLS client running in the page, over a Wisp v1 WebSocket (default `wss://anura.pro/`). TLS ends inside the page, so the Wisp server only sees encrypted bytes and never sees a token.

**Flow** (`src/auth.ts`):
1. `POST https://login.microsoftonline.com/consumers/oauth2/v2.0/devicecode`, form `client_id=c36a9fb6-4f2a-41ff-90bd-ae7cc92031eb&scope=XboxLive.signin offline_access`. The page shows `user_code` and the link `https://microsoft.com/link?otc=<code>` (with a QR code).
2. Poll `POST .../consumers/oauth2/v2.0/token` with `grant_type=urn:ietf:params:oauth:grant-type:device_code&device_code=...` every `interval` seconds while the answer is `authorization_pending`.
3. Xbox Live: `POST https://user.auth.xboxlive.com/user/authenticate` with `{"Properties":{"AuthMethod":"RPS","SiteName":"user.auth.xboxlive.com","RpsTicket":"d=<ms access token>"},"RelyingParty":"http://auth.xboxlive.com","TokenType":"JWT"}`. The reply carries `Token` and `uhs`.
4. XSTS: `POST https://xsts.auth.xboxlive.com/xsts/authorize` with `{"Properties":{"SandboxId":"RETAIL","UserTokens":[xbl]},"RelyingParty":"rp://api.minecraftservices.com/","TokenType":"JWT"}`. The `XErr` codes 2148916233, 2148916235, 2148916236/7 and 2148916238 are mapped to readable errors.
5. `POST https://api.minecraftservices.com/authentication/login_with_xbox` with `{"identityToken":"XBL3.0 x=<uhs>;<xsts>"}`. The reply has `access_token`.
6. `GET /entitlements/mcstore` and `GET /minecraft/profile` with `Bearer <mc token>`, which give the id, name and skins.
7. Server join: `POST https://sessionserver.mojang.com/session/minecraft/join` with `{selectedProfile, serverId: <hash>, accessToken}`.
8. WispCraft does **not** refresh: `deviceCodeAuth` keeps only the access token.

**License:** the repo has **no LICENSE file** (the GitHub license API answers 404), so all rights are reserved. MSA1 copies **no WispCraft code**. It uses only the published flow and the public client id. The client id belongs to whoever registered it, not to us (section 7).

## 3. Design for Webcraft beta.93

Webcraft's own path is the one the brief asks for, so MSA1 plugs into it instead of building a second login.

| Requirement | How it is met |
|---|---|
| Device code only; JJ types the code himself | Webcraft's Profile screen shows "Enter code XXXX at https://www.microsoft.com/link", and the "Open Microsoft Login" button opens `...?otc=<code>`. The password is typed only on Microsoft's own page. No Webcraft or MSA1 code sees it. |
| Tokens only in the browser, refreshed with the refresh token | The relay is **stateless** (the vex contract). `/auth/device/poll` returns an account blob `{v:1, msa:{refreshToken}, mc:{accessToken, expiresAt}, profile:{id,name}}`. Webcraft's vault seals it into its IndexedDB `webcraft_auth_vault_v1` and never hands it to Java or mods (`relayAuthRpcInternal` strips `account`, tokens and `refreshToken` before replying). The vault sends the blob back inside each `/auth/join`, `/auth/certificates` and `/auth/skin` request. When the MC token is within 60 s of expiry, the relay refreshes it (`grant_type=refresh_token`) and returns a **rotated** blob, which the vault stores. The relay writes nothing to disk and logs no token, body or query. |
| Auth over our own relay, no third-party proxy | `msa1relay.py` is bound to 127.0.0.1 and makes the HTTPS requests from JJ's PC. The browser to relay hop is `ws://127.0.0.1`, which the vault's `isTrustedRelayUrl` accepts only for localhost. I did not reuse 8765, because M1's `m1relay.py` answers every RPC with 404 and its test harness expects that relay unchanged. The new relay is built on the same framing, on port 8766. |
| Signed-in profile reaches Minecraft's User | The game side is Webcraft's own code: `WebRelayAuth` → `WebProfile.applySession(name)` and the linked skin. The **mod** side is recipe 340, because the mod bridge's `User.getProfileId()`, `Minecraft.getGameProfile()` and the local player's `getUUID()` were always `nameUUIDFromBytes("OfflinePlayer:"+name)`. 340 asks the vault's public `getPublicProfile()` (linked, username, uuid, with no token in it) and uses the real UUID when the account is linked and its name is the player's name. |
| Online-mode servers | Webcraft's `WebLoginHooks.beginRelayJoin` sends `/auth/join {serverId, publicKey, verifyToken}`. The relay makes the 16-byte shared secret, computes Minecraft's server hash, joins at sessionserver, and returns `sharedSecret` plus the RSA-PKCS#1-encrypted secret and verify token. Webcraft then turns on encryption. The game TCP goes over Wisp through the same relay, to public addresses only (private LAN ranges are refused, as are 127.0.0.1 ports not given in `--allow`). Chat signing uses `/auth/certificates`. |
| Offline "Player" when not signed in | No change. Not linked means 340 returns null and the old offline expression runs. The relay is used only when it is selected. |
| No mod's auth code skipped or stubbed | No mod class or port is changed. `getAccessToken()` stays redacted, as Webcraft's guard designs it. PolyPlus's own login is the next item (section 5). |

**One difference from WispCraft:** TLS for the auth hosts ends in the relay on JJ's PC, not in the page. So the relay process does see the tokens in memory while it forwards them. This is the vex model that Webcraft's vault is built for. It is acceptable here only because the relay is JJ's own local process and keeps nothing. The WispCraft-exact variant (TLS inside the page) would mean giving the vault a Wisp-backed `TCPSocket` for its built-in TLS 1.3 client ("direct-iwa" mode). That is a bigger change to the security-sealed vault and was not done (section 7).

## 4. Files

| file | bytes | sha256 (first 16) | what |
|---|---|---|---|
| `M\relay\msa1relay.py` | 15,523 | `A84AC04DDF2321D1` | The relay: `/health`, `/socket/` (socket-v1 RPC + Wisp), the forward (`POST /fwd` on 8767, `WS /fwd/ws`). |
| `M\relay\msa1auth.py` | 18,065 | `AE29D9A81CFEB920` | Stateless auth routes `/auth/device/start|poll`, `/auth/session`, `/auth/join`, `/auth/certificates`, `/auth/skin`, `/auth/health`. Flows: `wispcraft` (default) and `vex`. Includes stdlib RSA-PKCS#1 v1.5 and the server hash. |
| `M\recipes\340-MSA1-account-uuid-for-mods.json` | 3,929 | `6C53B695E96804B3` | 4 entries, `jvm:js_bridge.js`, each exact x1. |
| `M\tools\mk340.py` | 3,290 | `157E67A37A544399` | Generator; it also counts the anchors on the stock and b93-15-lithium bridges. |
| `M\tools\t340.js` | 2,727 | `8B99587BA5C055E8` | Checks the built bridge and runs the inserted helper with stand-ins. |
| `M\tools\test_msa1auth.py` | 14,419 | `390A862D67B2FF88` | Offline flow test on mocked Microsoft, Xbox and Mojang replies, plus the relay on temporary ports. |
| `M\research\wispcraft\`, `M\research\vex\` | | | Upstream copies: WispCraft at `64077e47`, vex at `36ae08f8`. |
| `M\work\` | | | `test_msa1auth.txt`, `t340-p.txt`, `t340-pL.txt`, `ms-endpoint-probe.txt`, `test-relay.log`, `smoke.log`. |
| `M\scratch\p\build.log`, `M\scratch\pL\build.log` | | | The scratch build logs. I deleted the HTML files and extracted copies afterwards. |

**Fold-in for the next preview:**
- Add `MSA1-microsoft-login\recipes` as the last extra recipe dir on both b93-15 lines.
- No ports are added.
- Expected in the build log: `MSA1-340-user`, `-engine-user`, `-local-player` and `-game-profile` `jvm:js_bridge.js exact x1`.
- This changes the jvm cache tag (scratch: `wc-7882277864` plain, `wc-1aa288c499` Lithium), so that preview's first start is cold.

## 5. Forward contract (for the PolyPlus login item; it needs no relay change)

The relay forwards **only** to an allowlist: by default `sessionserver.mojang.com`, `api.minecraftservices.com` and `plus.polyfrost.org`. The last is PolyPlus's API and WebSocket host (NET1 section 4). Add more with `--forward-host <host>` (for example `data-v2.polyfrost.org` for the ToS and bad-mods files, which NET1 also found CORS-blocked).
- **Only https/wss on port 443.** No userinfo is allowed.
- **Callers:** only pages whose `Origin` is `null` (the file:// preview) or localhost may use it (`--allow-origin` adds more). Any other origin gets 403 with **no** CORS header.
- **Other hosts** get 403 `forward_denied`. The relay adds no CORS opening for them.
- **What is logged:** method, host, path without the query, status and byte count only. Headers, bodies and tokens pass through and are never logged.

**HTTP:** `POST http://127.0.0.1:8767/fwd`, with body:

```json
{"method":"POST","url":"https://plus.polyfrost.org/account/login?username=..&serverId=..","headers":{"Authorization":"Bearer ...","Content-Type":"application/json"},"bodyB64":"<base64 or omitted>"}
```

- The reply is `200 {"status":<upstream status>,"headers":{},"bodyB64":"<base64>"}` with `Access-Control-Allow-Origin` set to the caller's origin.
- Hop-by-hop and browser headers are dropped (Host, Origin, Referer, Cookie, Content-Length, ...). A missing User-Agent becomes `Webcraft-MSA1-relay`.
- Redirects are not followed.
- The body limit is 8 MB.
- An upstream failure gives 502 `upstream_unavailable`.

**WebSocket:** connect to `ws://127.0.0.1:8766/fwd/ws` with subprotocol `msa1-fwd-v1`.
1. The first text message is `{"url":"wss://plus.polyfrost.org/websocket","headers":{"Authorization":"Bearer <polyplus token>"}}`. These are the headers a browser WebSocket cannot send.
2. The relay opens the upstream socket with those headers and answers `{"open":true,"status":101}`, or `{"open":false,"status":401,"message":"..."}`.
3. After that, text and binary frames are piped both ways unchanged.

**Session join:** PolyPlus's raw join (any serverId) can be a forward `POST https://sessionserver.mojang.com/session/minecraft/join`. The mc access token stays sealed in Webcraft's vault and is never given to mods. So the PolyPlus item has to have the vault make that call, or add an `/auth/*` route. The relay's `/auth/*` list is in `msa1auth.Auth.dispatch`; the vault's allowlist is frozen at the five paths in section 3. That is the one part of PolyPlus login that this contract alone does not settle.

## 6. How JJ signs in (step by step, later, in his own Chrome)

1. Start the relay. Leave this window open while playing.

   ```run-yourself
   python "C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\MSA1-microsoft-login\relay\msa1relay.py"
   ```

   It prints `MSA1 relay ws://127.0.0.1:8766/socket/ (flow wispcraft) ...`. It needs Python's `websockets` package, which is already installed (M1's relay uses it).
2. Open the preview that has recipe 340. From the title screen open **Relays**. In "Add a relay" type `http://127.0.0.1:8766`, press **Add**, then select it (**Relay N**). It shows a ping in ms.
3. Open **Profile**, switch to the **Microsoft** tab, and press **Link Microsoft Account**. The screen shows "Enter code ABCD1234 at https://www.microsoft.com/link".
4. Press **Open Microsoft Login**, or open microsoft.com/link yourself. Type the code there, sign in to Microsoft on Microsoft's page, and accept. The password is typed only on Microsoft's page.
5. Within about 5 to 10 s the Profile screen shows **"Linked as <your Minecraft name>"**, and the relay window shows `RPC /auth/device/poll -> 200` (with no token). Your skin loads from your account.
6. Console checks:
   - `[26.3-web]` profile lines showing the real name;
   - once a mod asks for the player's UUID, `[MSA1] mods see the signed-in account <name> (<uuid>, relay)`;
   - joining an online-mode server should log in with no "Failed to verify username".
7. After a reload you stay signed in, because the vault restores the account from IndexedDB. **Unlink Account** in Profile removes it. "Player" comes back when the account is unlinked or Offline is chosen.

## 7. Unproven, limits, licenses

**Not run yet:**
- No browser run and no real sign-in. These are unproven live:
  - Webcraft's Profile screen accepting this relay;
  - the real Microsoft, Xbox and Minecraft replies (the test uses mocks shaped like WispCraft's and vex's parsers);
  - an online-mode join through the relay;
  - the `[MSA1]` line.
- **Real endpoint checks** (`M\work\ms-endpoint-probe.txt`):
  - With no client_id: `400 AADSTS900144`.
  - With `c36a9fb6-...` and a made-up scope: `400 invalid_scope AADSTS70011`. This means the app id exists and accepts consumer device-code requests. An unknown id gives `AADSTS700016 ... not found`.
  - The device-code reply has no `Access-Control-Allow-Origin`, which is why a relay is needed.
  - No device code was requested.

**Limits:**
- **Client id.** `c36a9fb6-...` is not ours: WispCraft and Webcraft's vault both use it. Microsoft or its owner could disable it. Fallback: `--flow vex` switches to vex's client (`00000000441cc96b` on login.live.com). Registering JJ's own Azure app id would need JJ's Microsoft sign-in.
- **The relay sees tokens in memory** while it forwards them (section 3). It is local-only and keeps nothing, but anyone who can run code as JJ on his PC could read them.
- **Who can reach the relay.** Wisp CONNECT is open to public internet hosts for any page that can reach 127.0.0.1:8766. The `/auth/*` RPC takes no relay token, and Webcraft's vault sends none for a custom relay. A web page JJ visits while the relay runs could start a device-code sign-in, but it cannot complete one without JJ typing the code.
  - shortcut: no `RELAY_TOKEN` check; add one (vex's `?token=`) if the relay is ever run off localhost.
- **Stale cached UUID.** Recipe 340 keeps the player's cached UUID keyed by name, so a sign-in made while already in a world shows the new UUID only after rejoin. If JJ is linked but picks Offline with the *same* name, mods would see the real UUID.
- **PolyPlus login itself** (Polyfrost API through the forward, the WebSocket with its header, and the raw session join) is the next item. The bridge's `MinecraftSessionService.joinServer` still throws `SecurityException: Direct session joinServer blocked` for mods.

**Licenses:**
- WispCraft has no license; nothing was copied from it.
- vex is Apache-2.0. MSA1 reimplements its documented JSON contract in Python and copies no Rust code. vex's source is kept in `research\` for reference only, with its license notice in the repo.
- Webcraft code was only patched by recipe, as the other items do.
