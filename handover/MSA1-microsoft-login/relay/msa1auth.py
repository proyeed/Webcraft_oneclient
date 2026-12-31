"""MSA1: stateless Microsoft / Minecraft sign-in for Webcraft's relay auth RPC.

Speaks the contract Webcraft beta.93's sealed vault (inline/0.js, relayAuthRpcInternal) and
WebRelayAuth.java call: /auth/device/start, /auth/device/poll, /auth/session, /auth/join,
/auth/certificates, /auth/skin, /auth/health. The JSON shapes follow chiikabu/vex src/auth.rs
(Apache-2.0, commit 36ae08f8), the relay Webcraft's README names; this is a fresh Python
implementation of the same contract, not a copy of vex code.

The sign-in steps are WispCraft's (MercuryWorkshop/wispcraft src/auth.ts, commit 64077e47):
device code at login.microsoftonline.com/consumers with client id c36a9fb6-... and scope
"XboxLive.signin offline_access", then Xbox Live (RpsTicket "d=<token>"), XSTS for
rp://api.minecraftservices.com/, login_with_xbox, minecraft/profile. Webcraft's own vault
uses the same client id for its direct mode (DEFAULT_MS_CLIENT_ID).

Stateless: nothing is written to disk or kept in memory between requests. The account blob
{v:1, msa:{refreshToken}, mc:{accessToken, expiresAt}, profile:{id,name}} goes back to the
page, which seals it in its own IndexedDB vault (webcraft_auth_vault_v1) and sends it back
inside each /auth/join, /auth/certificates and /auth/skin request. No token is ever logged.

`http` is injectable so tools/test_msa1auth.py can run the whole flow on recorded replies.
"""
import base64, hashlib, json, os, secrets, time, urllib.error, urllib.parse, urllib.request

BLOB_VERSION = 1
CONTRACT_VERSION = 2
SKEW_MS = 60_000
MAX_BODY = 512 * 1024
MAX_SKIN = 256 * 1024

CLIENTS = {
    # WispCraft's flow (also Webcraft's direct-mode client id). Default.
    "wispcraft": {
        "client_id": "c36a9fb6-4f2a-41ff-90bd-ae7cc92031eb",
        "scope": "XboxLive.signin offline_access",
        "devicecode": "https://login.microsoftonline.com/consumers/oauth2/v2.0/devicecode",
        "token": "https://login.microsoftonline.com/consumers/oauth2/v2.0/token",
        "rps": "d=",
    },
    # vex's default (legacy live.com Xbox client). Kept as a fallback if Microsoft ever
    # refuses the first client id.
    "vex": {
        "client_id": "00000000441cc96b",
        "scope": "service::user.auth.xboxlive.com::MBI_SSL",
        "devicecode": "https://login.live.com/oauth20_connect.srf",
        "token": "https://login.live.com/oauth20_token.srf",
        "rps": "t=",
    },
}
XBL = "https://user.auth.xboxlive.com/user/authenticate"
XSTS = "https://xsts.auth.xboxlive.com/xsts/authorize"
MC_LOGIN = "https://api.minecraftservices.com/authentication/login_with_xbox"
PROFILE = "https://api.minecraftservices.com/minecraft/profile"
CERTS = "https://api.minecraftservices.com/player/certificates"
JOIN = "https://sessionserver.mojang.com/session/minecraft/join"
SKIN_HOST = "textures.minecraft.net"


class AuthError(Exception):
    def __init__(self, code, message, status):
        super().__init__(message)
        self.code, self.message, self.status = code, message, status


def now_ms():
    return int(time.time() * 1000)


def urllib_http(method, url, headers, body, limit=MAX_BODY):
    """Real HTTPS from this PC. Returns (status, bytes). Redirects are not followed."""
    class NoRedirect(urllib.request.HTTPRedirectHandler):
        def redirect_request(self, *a, **k):
            return None
    opener = urllib.request.build_opener(NoRedirect)
    req = urllib.request.Request(url, data=body, method=method, headers=headers)
    try:
        with opener.open(req, timeout=15) as r:
            return r.status, r.read(limit + 1)[:limit + 1]
    except urllib.error.HTTPError as e:
        return e.code, e.read(limit + 1)
    except Exception as e:
        raise AuthError("upstream_unavailable", "upstream request failed (%s)" % type(e).__name__, 502)


def _json(data):
    if len(data) > MAX_BODY:
        raise AuthError("upstream_invalid", "upstream response is too large", 502)
    if not data:
        return {}
    try:
        v = json.loads(data.decode("utf8"))
        return v if isinstance(v, dict) else {"_value": v}
    except Exception:
        return {"_raw": data[:200].decode("utf8", "replace")}


def mc_hex_digest(d):
    """Minecraft's signed SHA-1 hex (BigInteger(digest).toString(16))."""
    n = int.from_bytes(d, "big", signed=True)
    return ("-" if n < 0 else "") + format(abs(n), "x")


def server_hash(server_id, secret, der):
    h = hashlib.sha1()
    h.update(server_id.encode("latin-1", "replace"))
    h.update(secret)
    h.update(der)
    return mc_hex_digest(h.digest())


# --- RSA PKCS#1 v1.5 encryption from an SPKI DER key (stdlib only) -------------------------
def _der(buf, i):
    tag = buf[i]; ln = buf[i + 1]; i += 2
    if ln & 0x80:
        k = ln & 0x7F
        ln = int.from_bytes(buf[i:i + k], "big"); i += k
    return tag, buf[i:i + ln], i + ln


def rsa_public_key(der):
    """(n, e) from SubjectPublicKeyInfo DER, the form ClientboundHelloPacket carries."""
    try:
        tag, spki, _ = _der(der, 0)
        if tag != 0x30: raise ValueError
        tag, alg, i = _der(spki, 0)
        if tag != 0x30 or b"\x2a\x86\x48\x86\xf7\x0d\x01\x01\x01" not in alg: raise ValueError
        tag, bits, _ = _der(spki, i)
        if tag != 0x03 or bits[0] != 0: raise ValueError
        tag, seq, _ = _der(bits[1:], 0)
        tag, n, j = _der(seq, 0)
        tag2, e, _ = _der(seq, j)
        n = int.from_bytes(n, "big"); e = int.from_bytes(e, "big")
        if n.bit_length() < 512 or e < 3: raise ValueError
        return n, e
    except AuthError:
        raise
    except Exception:
        raise AuthError("bad_request", "publicKey is not a base64 SPKI DER RSA key", 400)


def rsa_encrypt(key, msg):
    n, e = key
    k = (n.bit_length() + 7) // 8
    if len(msg) > k - 11:
        raise AuthError("bad_request", "message too long for the key", 400)
    ps = b""
    while len(ps) < k - 3 - len(msg):
        ps += bytes(b for b in secrets.token_bytes(k) if b)
    em = b"\x00\x02" + ps[:k - 3 - len(msg)] + b"\x00" + msg
    return pow(int.from_bytes(em, "big"), e, n).to_bytes(k, "big")


class Auth:
    def __init__(self, client="wispcraft", http=urllib_http, clock=now_ms, log=lambda *a: None):
        self.c = CLIENTS[client]
        self.client_name = client
        self.http, self.clock, self.log = http, clock, log

    # --- upstream helpers ---
    def _form(self, url, fields):
        body = urllib.parse.urlencode(fields).encode()
        st, data = self.http("POST", url, {"Content-Type": "application/x-www-form-urlencoded",
                                           "Accept": "application/json"}, body)
        return st, _json(data)

    def _post_json(self, url, obj, bearer=None):
        h = {"Content-Type": "application/json", "Accept": "application/json"}
        if bearer: h["Authorization"] = "Bearer " + bearer
        st, data = self.http("POST", url, h, json.dumps(obj).encode() if obj is not None else b"")
        return st, _json(data)

    def _get(self, url, bearer, limit=MAX_BODY):
        st, data = self.http("GET", url, {"Authorization": "Bearer " + bearer, "Accept": "application/json"}, None)
        return st, data

    # --- routes ---
    def dispatch(self, path, body):
        if not isinstance(body, dict): body = {}
        routes = {
            "/auth/device/start": self.device_start, "/auth/device/poll": self.device_poll,
            "/auth/session": self.session, "/auth/join": self.join,
            "/auth/certificates": self.certificates, "/auth/skin": self.skin,
            "/auth/health": lambda b: {"ok": True, "clientId": self.c["client_id"], "stateless": True,
                                       "contract": CONTRACT_VERSION, "flow": self.client_name},
        }
        fn = routes.get(path)
        try:
            if not fn:
                raise AuthError("bad_path", "auth RPC path is not allowed", 400)
            return 200, fn(body)
        except AuthError as e:
            self.log("[auth]", path, "->", e.status, e.code, e.message)
            return e.status, {"error": e.code, "message": e.message}

    def device_start(self, body):
        st, r = self._form(self.c["devicecode"], {"client_id": self.c["client_id"], "scope": self.c["scope"],
                                                  "response_type": "device_code"})
        if st != 200 or not r.get("device_code") or not r.get("user_code"):
            raise AuthError("device_start_failed", r.get("error_description") or r.get("error") or "HTTP %d" % st, 502)
        uri = r.get("verification_uri") or "https://www.microsoft.com/link"
        return {"deviceCode": r["device_code"], "userCode": r["user_code"], "verificationUri": uri,
                "verificationUriComplete": uri + "?otc=" + urllib.parse.quote(r["user_code"]),
                "expiresIn": r.get("expires_in", 900), "interval": r.get("interval", 5), "message": r.get("message")}

    def device_poll(self, body):
        dc = body.get("deviceCode")
        if not isinstance(dc, str) or not dc:
            raise AuthError("bad_request", "deviceCode is required", 400)
        st, r = self._form(self.c["token"], {"client_id": self.c["client_id"], "device_code": dc,
                                             "grant_type": "urn:ietf:params:oauth:grant-type:device_code"})
        if st != 200:
            err = r.get("error")
            if err == "authorization_pending": return {"status": "pending"}
            if err == "slow_down": return {"status": "pending", "slowDown": True}
            if err in ("authorization_declined", "access_denied"):
                raise AuthError("declined", "the user declined the sign-in", 403)
            if err in ("expired_token", "code_expired"):
                raise AuthError("expired", "the device code expired; start again", 408)
            raise AuthError("device_poll_failed", r.get("error_description") or err or "HTTP %d" % st, 502)
        rt, at = r.get("refresh_token"), r.get("access_token")
        if not rt or not at:
            raise AuthError("upstream_invalid", "device token response omitted a token", 502)
        mc = self._xbox_chain(at)
        prof = self._profile(mc["accessToken"])
        return {"status": "ok", "account": self._blob(rt, mc, prof), "profile": {"id": prof["id"], "name": prof["name"]}}

    def _blob(self, refresh_token, mc, prof):
        return {"v": BLOB_VERSION, "msa": {"refreshToken": refresh_token},
                "mc": {"accessToken": mc["accessToken"], "expiresAt": mc["expiresAt"]},
                "profile": {"id": prof["id"], "name": prof["name"]}}

    def _xbox_chain(self, msa_token):
        st, xbl = self._post_json(XBL, {"Properties": {"AuthMethod": "RPS", "SiteName": "user.auth.xboxlive.com",
                                                       "RpsTicket": self.c["rps"] + msa_token},
                                        "RelyingParty": "http://auth.xboxlive.com", "TokenType": "JWT"})
        if st != 200 or not xbl.get("Token"):
            raise AuthError("xbl_failed", "Xbox Live rejected the token (HTTP %d)" % st, 502)
        try:
            uhs = xbl["DisplayClaims"]["xui"][0]["uhs"]
        except Exception:
            raise AuthError("xbl_failed", "Xbox Live returned no user hash", 502)
        st, xsts = self._post_json(XSTS, {"Properties": {"SandboxId": "RETAIL", "UserTokens": [xbl["Token"]]},
                                          "RelyingParty": "rp://api.minecraftservices.com/", "TokenType": "JWT"})
        if st != 200 or not xsts.get("Token"):
            raise AuthError("xsts_failed", xsts_reason(st, xsts), 403)
        st, mc = self._post_json(MC_LOGIN, {"identityToken": "XBL3.0 x=%s;%s" % (uhs, xsts["Token"])})
        if st != 200 or not mc.get("access_token"):
            raise AuthError("mc_login_failed", "Minecraft services said HTTP %d" % st, 502)
        return {"accessToken": mc["access_token"], "expiresAt": self.clock() + int(mc.get("expires_in") or 86400) * 1000}

    def _profile(self, mc_token):
        st, data = self._get(PROFILE, mc_token)
        r = _json(data)
        if st == 404:
            raise AuthError("no_profile", "this account does not own Minecraft: Java Edition", 403)
        if st != 200 or not r.get("id") or not r.get("name"):
            raise AuthError("profile_failed", "HTTP %d" % st, 502)
        skin = next((s for s in r.get("skins") or [] if isinstance(s, dict) and s.get("state") == "ACTIVE"), None)
        return {"id": r["id"], "name": r["name"], "skinUrl": skin.get("url") if skin else None,
                "model": ("slim" if skin.get("variant") == "SLIM" else "classic") if skin else None}

    def _ensure(self, account):
        """The page's blob -> (blob, mc token, public profile, refreshed). Refreshes when the MC token is near expiry."""
        if not isinstance(account, dict) or account.get("v") != BLOB_VERSION:
            raise AuthError("reauth_required", "no stored account; run the device flow", 401)
        rt = (account.get("msa") or {}).get("refreshToken")
        if not rt:
            raise AuthError("reauth_required", "no stored account; run the device flow", 401)
        mc = account.get("mc") or {}
        prof = account.get("profile") or {}
        if mc.get("accessToken") and prof.get("id") and int(mc.get("expiresAt") or 0) - SKEW_MS > self.clock():
            return account, mc["accessToken"], {"id": prof["id"], "name": prof.get("name")}, False
        st, r = self._form(self.c["token"], {"client_id": self.c["client_id"], "grant_type": "refresh_token",
                                             "refresh_token": rt, "scope": self.c["scope"]})
        if st != 200 or not r.get("access_token"):
            raise AuthError("reauth_required", r.get("error_description") or "the refresh token is no longer valid", 401)
        new_mc = self._xbox_chain(r["access_token"])
        p = self._profile(new_mc["accessToken"])
        blob = self._blob(r.get("refresh_token") or rt, new_mc, p)
        return blob, new_mc["accessToken"], blob["profile"], True

    def session(self, body):
        blob, _, prof, refreshed = self._ensure(body.get("account"))
        return {"account": blob, "profile": prof, "expiresAt": blob["mc"]["expiresAt"], "refreshed": refreshed}

    def join(self, body):
        """Online-mode server login (WebLoginHooks.beginRelayJoin): the relay makes the shared secret,
        joins at sessionserver with the server hash, and returns the RSA-encrypted secret and verify token."""
        sid = body.get("serverId")
        if body.get("raw") is True:
            return self.join_raw(body)
        pk = body.get("publicKey")
        if not isinstance(sid, str) or len(sid) > 20:
            raise AuthError("bad_request", "serverId is required", 400)
        if not isinstance(pk, str) or not pk:
            raise AuthError("bad_request", "publicKey (base64 DER) is required", 400)
        try:
            der = base64.b64decode(pk, validate=True)
        except Exception:
            raise AuthError("bad_request", "publicKey is not a base64 SPKI DER RSA key", 400)
        key = rsa_public_key(der)
        blob, token, prof, _ = self._ensure(body.get("account"))
        secret = secrets.token_bytes(16)
        h = server_hash(sid, secret, der)
        st, r = self._post_json(JOIN, {"accessToken": token, "selectedProfile": prof["id"], "serverId": h})
        if st not in (200, 204):
            raise AuthError("join_failed", r.get("errorMessage") or "sessionserver said HTTP %d" % st, 502)
        vt = body.get("verifyToken") or ""
        try:
            vt_bytes = base64.b64decode(vt, validate=True) if vt else b""
        except Exception:
            raise AuthError("bad_request", "verifyToken is not base64", 400)
        b64 = lambda b: base64.b64encode(b).decode()
        return {"account": blob, "profile": prof, "serverIdHash": h, "sharedSecret": b64(secret),
                "encryptedSharedSecret": b64(rsa_encrypt(key, secret)),
                "encryptedVerifyToken": b64(rsa_encrypt(key, vt_bytes)) if vt_bytes else None}

    def join_raw(self, body):
        """PP2: a mod's own session join (PolyPlus's PolyAuthorization). The mod picked the serverId and its
        service checks hasJoined(username, serverId) itself, so the id is sent to sessionserver as given.
        Only the result goes back; the token never leaves the relay or the page's vault."""
        sid = body.get("serverId")
        if not isinstance(sid, str) or not (1 <= len(sid) <= 64) or not all(c.isalnum() or c in "-_" for c in sid):
            raise AuthError("bad_request", "serverId must be 1-64 letters, digits, '-' or '_'", 400)
        blob, token, prof, _ = self._ensure(body.get("account"))
        want = str(body.get("selectedProfile") or "").replace("-", "").lower()
        if want and want != str(prof["id"]).replace("-", "").lower():
            raise AuthError("profile_mismatch", "selectedProfile is not the signed-in account", 403)
        st, r = self._post_json(JOIN, {"accessToken": token, "selectedProfile": prof["id"], "serverId": sid})
        if st not in (200, 204):
            raise AuthError("join_failed", r.get("errorMessage") or "sessionserver said HTTP %d" % st, 403 if st in (401, 403) else 502)
        return {"account": blob, "profile": prof, "joined": True}

    def certificates(self, body):
        blob, token, prof, _ = self._ensure(body.get("account"))
        st, r = self._post_json(CERTS, None, bearer=token)
        if st != 200:
            raise AuthError("certificates_failed", "HTTP %d" % st, 502)
        kp = r.get("keyPair") or {}
        return {"account": blob, "profile": prof, "privateKey": kp.get("privateKey"), "publicKey": kp.get("publicKey"),
                "publicKeySignature": r.get("publicKeySignature"), "publicKeySignatureV2": r.get("publicKeySignatureV2"),
                "expiresAt": r.get("expiresAt"), "refreshedAfter": r.get("refreshedAfter")}

    def skin(self, body):
        blob, token, prof, _ = self._ensure(body.get("account"))
        p = self._profile(token)
        png = None
        if p.get("skinUrl"):
            u = urllib.parse.urlsplit(p["skinUrl"])
            if u.hostname != SKIN_HOST:
                raise AuthError("skin_failed", "skin URL is not on textures.minecraft.net", 502)
            st, data = self.http("GET", urllib.parse.urlunsplit(("https",) + tuple(u[1:])), {}, None, MAX_SKIN)
            if st != 200 or len(data) > MAX_SKIN or not data.startswith(b"\x89PNG\r\n\x1a\n"):
                raise AuthError("skin_failed", "the skin download was not a PNG (HTTP %d)" % st, 502)
            png = base64.b64encode(data).decode()
        return {"account": blob, "profile": prof, "skinPng": png, "model": p.get("model")}


def xsts_reason(st, body):
    code = str(body.get("XErr") or "")
    return {
        "2148916233": "this Microsoft account has no Xbox profile -- create one at xbox.com first",
        "2148916235": "Xbox Live is not available in this account's country",
        "2148916236": "this account needs adult verification (South Korea)",
        "2148916237": "this account needs adult verification (South Korea)",
        "2148916238": "this is a child account and needs to be added to a family group",
        "2148916227": "this account was banned from Xbox Live",
    }.get(code) or body.get("Message") or "XSTS refused the token (HTTP %d)" % st
