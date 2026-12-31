"""Offline test of the MSA1 relay: the whole sign-in, refresh, join, certificates and skin flow on mocked
Microsoft / Xbox / Minecraft replies, plus the relay's WebSocket RPC, Wisp policy and forward allowlist on a
temporary port. No real account and no real Microsoft endpoint are used."""
import asyncio, base64, hashlib, json, os, random, sys, urllib.parse

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "relay"))
import msa1auth
from msa1auth import Auth

FAILS = []
def check(name, cond, extra=""):
    print(("ok   " if cond else "FAIL ") + name + ("" if cond else "  " + str(extra)))
    if not cond: FAILS.append(name)

# ---------- 1. Minecraft hash vectors (wiki.vg) ----------
for name, want in (("Notch", "4ed1f46bbe04bc756bcb17c0c7ce3e4632f06a48"),
                   ("jeb_", "-7c9d5b0044c130109a5d7b5fb5c317c02b4e28c1"),
                   ("simon", "88e16a1019277b15d58faf0541e11910eb756f6")):
    check("mc_hex_digest " + name, msa1auth.mc_hex_digest(hashlib.sha1(name.encode()).digest()) == want)

# ---------- 2. RSA key for the join test (pure Python, test only) ----------
def is_prime(n):
    if n < 4: return n in (2, 3)
    d, s = n - 1, 0
    while d % 2 == 0: d //= 2; s += 1
    for _ in range(24):
        x = pow(random.randrange(2, n - 2), d, n)
        if x in (1, n - 1): continue
        for _ in range(s - 1):
            x = pow(x, 2, n)
            if x == n - 1: break
        else: return False
    return True
def prime(bits):
    while True:
        c = random.getrandbits(bits) | (1 << bits - 1) | 1
        if is_prime(c): return c
random.seed(1234)
e = 65537
while True:
    p, q = prime(512), prime(512)
    phi = (p - 1) * (q - 1)
    if p != q and phi % e: break
n = p * q; d = pow(e, -1, phi)
def der_len(l): return bytes([l]) if l < 128 else bytes([0x80 | ((l.bit_length() + 7) // 8)]) + l.to_bytes((l.bit_length() + 7) // 8, "big")
def tlv(t, b): return bytes([t]) + der_len(len(b)) + b
def dint(v): b = v.to_bytes((v.bit_length() + 8) // 8, "big"); return tlv(2, b)
rsakey = tlv(0x30, dint(n) + dint(e))
spki = tlv(0x30, tlv(0x30, tlv(6, bytes.fromhex("2a864886f70d010101")) + b"\x05\x00") + tlv(3, b"\x00" + rsakey))
def rsa_decrypt(c):
    m = pow(int.from_bytes(c, "big"), d, n).to_bytes(128, "big")
    assert m[:2] == b"\x00\x02"
    return m[m.index(b"\x00", 2) + 1:]
check("rsa_public_key parses SPKI", msa1auth.rsa_public_key(spki) == (n, e))

# ---------- 3. Mocked upstream ----------
class Mock:
    def __init__(self):
        self.calls = []; self.polls = 0; self.clock = 1_000_000_000_000
        self.refresh_ok = True; self.owns = True
    def now(self): return self.clock
    def __call__(self, method, url, headers, body, limit=None):
        u = urllib.parse.urlsplit(url); key = u.netloc + u.path
        form = dict(urllib.parse.parse_qsl(body.decode())) if body and headers.get("Content-Type", "").startswith("application/x-www") else None
        js = json.loads(body) if body and headers.get("Content-Type") == "application/json" else None
        self.calls.append((method, key, form, js, headers.get("Authorization")))
        R = lambda st, o: (st, json.dumps(o).encode())
        if key == "login.microsoftonline.com/consumers/oauth2/v2.0/devicecode":
            if form.get("client_id") != "c36a9fb6-4f2a-41ff-90bd-ae7cc92031eb" or form.get("scope") != "XboxLive.signin offline_access":
                return R(400, {"error": "invalid_request"})
            return R(200, {"device_code": "DEV-CODE-1", "user_code": "ABCD1234", "verification_uri": "https://www.microsoft.com/link", "expires_in": 900, "interval": 5, "message": "To sign in..."})
        if key == "login.microsoftonline.com/consumers/oauth2/v2.0/token":
            if form.get("grant_type") == "refresh_token":
                if not self.refresh_ok or form.get("refresh_token") != "RT-1": return R(400, {"error": "invalid_grant", "error_description": "AADSTS70000: refresh token expired"})
                return R(200, {"access_token": "MSA-AT-2", "refresh_token": "RT-2", "expires_in": 3600})
            assert form.get("device_code") == "DEV-CODE-1"
            self.polls += 1
            if self.polls == 1: return R(400, {"error": "authorization_pending"})
            if self.polls == 2: return R(400, {"error": "slow_down"})
            return R(200, {"access_token": "MSA-AT-1", "refresh_token": "RT-1", "expires_in": 3600})
        if key == "user.auth.xboxlive.com/user/authenticate":
            tk = js["Properties"]["RpsTicket"]
            if not tk.startswith("d=MSA-AT-"): return R(400, {})
            return R(200, {"Token": "XBL-" + tk[2:], "DisplayClaims": {"xui": [{"uhs": "UHS9"}]}})
        if key == "xsts.auth.xboxlive.com/xsts/authorize":
            if js["RelyingParty"] != "rp://api.minecraftservices.com/": return R(400, {})
            return R(200, {"Token": "XSTS-" + js["Properties"]["UserTokens"][0], "DisplayClaims": {"xui": [{"uhs": "UHS9"}]}})
        if key == "api.minecraftservices.com/authentication/login_with_xbox":
            if not js["identityToken"].startswith("XBL3.0 x=UHS9;XSTS-XBL-"): return R(400, {})
            return R(200, {"access_token": "MC-" + js["identityToken"].split("XBL-")[1], "expires_in": 86400})
        if key == "api.minecraftservices.com/minecraft/profile":
            if not self.owns: return R(404, {"error": "NOT_FOUND"})
            return R(200, {"id": "0123456789abcdef0123456789abcdef", "name": "JJsRealName",
                           "skins": [{"state": "ACTIVE", "url": "http://textures.minecraft.net/texture/abc", "variant": "SLIM"}]})
        if key == "api.minecraftservices.com/player/certificates":
            return R(200, {"keyPair": {"privateKey": "PRIV", "publicKey": "PUB"}, "publicKeySignatureV2": "SIG2", "expiresAt": "2027-01-01T00:00:00Z", "refreshedAfter": "2026-12-31T00:00:00Z"})
        if key == "sessionserver.mojang.com/session/minecraft/join":
            self.joined = js
            return (204, b"")
        if key == "textures.minecraft.net/texture/abc":
            return (200, b"\x89PNG\r\n\x1a\n" + b"x" * 40)
        return R(599, {"unmocked": key})

m = Mock()
logs = []
a = Auth("wispcraft", http=m, clock=m.now, log=lambda *x: logs.append(" ".join(map(str, x))))

st, b = a.dispatch("/auth/device/start", {})
check("device/start 200", st == 200 and b["userCode"] == "ABCD1234" and b["deviceCode"] == "DEV-CODE-1", (st, b))
check("device/start link", b.get("verificationUri") == "https://www.microsoft.com/link" and b.get("verificationUriComplete") == "https://www.microsoft.com/link?otc=ABCD1234")
st, b = a.dispatch("/auth/device/poll", {"deviceCode": "DEV-CODE-1"})
check("poll pending", st == 200 and b == {"status": "pending"}, b)
st, b = a.dispatch("/auth/device/poll", {"deviceCode": "DEV-CODE-1"})
check("poll slow_down", st == 200 and b.get("slowDown") is True, b)
st, b = a.dispatch("/auth/device/poll", {"deviceCode": "DEV-CODE-1"})
acct = b.get("account") or {}
check("poll ok -> account blob", st == 200 and b.get("status") == "ok" and acct.get("v") == 1
      and acct["msa"]["refreshToken"] == "RT-1" and acct["mc"]["accessToken"] == "MC-MSA-AT-1"
      and acct["profile"] == {"id": "0123456789abcdef0123456789abcdef", "name": "JJsRealName"}, b)
check("poll ok -> public profile", b.get("profile", {}).get("name") == "JJsRealName")
check("xbl used RpsTicket d=", any(c[1] == "user.auth.xboxlive.com/user/authenticate" and c[3]["Properties"]["RpsTicket"] == "d=MSA-AT-1" for c in m.calls))
check("profile read with Bearer MC token", any(c[1].endswith("/minecraft/profile") and c[4] == "Bearer MC-MSA-AT-1" for c in m.calls))

# join (key exchange, as WebLoginHooks.beginRelayJoin sends it)
vt = b"\x01\x02\x03\x04"
st, j = a.dispatch("/auth/join", {"account": acct, "serverId": "", "publicKey": base64.b64encode(spki).decode(), "verifyToken": base64.b64encode(vt).decode()})
ok = st == 200
if ok:
    secret = base64.b64decode(j["sharedSecret"])
    ok = (len(secret) == 16 and rsa_decrypt(base64.b64decode(j["encryptedSharedSecret"])) == secret
          and rsa_decrypt(base64.b64decode(j["encryptedVerifyToken"])) == vt
          and m.joined["serverId"] == msa1auth.server_hash("", secret, spki) == j["serverIdHash"]
          and m.joined["accessToken"] == "MC-MSA-AT-1" and m.joined["selectedProfile"] == "0123456789abcdef0123456789abcdef")
check("join: secret, RSA blobs, server hash, session join body", ok, (st, j))
st, j2 = a.dispatch("/auth/join", {"account": acct, "serverId": "", "publicKey": "!!notbase64"})
check("join: bad key -> 400", st == 400 and j2["error"] == "bad_request", j2)
st, j3 = a.dispatch("/auth/join", {"serverId": "", "publicKey": base64.b64encode(spki).decode()})
check("join: no account -> 401 reauth_required", st == 401 and j3["error"] == "reauth_required", j3)

st, c = a.dispatch("/auth/certificates", {"account": acct})
check("certificates", st == 200 and c["privateKey"] == "PRIV" and c["publicKeySignatureV2"] == "SIG2" and c["account"] == acct, c)
st, s = a.dispatch("/auth/skin", {"account": acct})
check("skin png + slim", st == 200 and base64.b64decode(s["skinPng"]).startswith(b"\x89PNG") and s["model"] == "slim", s)

# refresh: MC token expired -> refresh token -> new chain, rotated blob
m.clock += 90_000_000
n0 = len(m.calls)
st, r = a.dispatch("/auth/session", {"account": acct})
check("session refresh rotates blob", st == 200 and r["refreshed"] and r["account"]["msa"]["refreshToken"] == "RT-2"
      and r["account"]["mc"]["accessToken"] == "MC-MSA-AT-2", r)
check("refresh used grant_type=refresh_token", any(c[2] and c[2].get("grant_type") == "refresh_token" for c in m.calls[n0:]))
m.refresh_ok = False
st, r = a.dispatch("/auth/session", {"account": acct})
check("dead refresh token -> 401 reauth_required", st == 401 and r["error"] == "reauth_required", r)

m2 = Mock(); m2.owns = False; m2.polls = 2
a2 = Auth("wispcraft", http=m2, clock=m2.now)
st, r = a2.dispatch("/auth/device/poll", {"deviceCode": "DEV-CODE-1"})
check("no Java Edition -> 403 no_profile", st == 403 and r["error"] == "no_profile", r)
st, r = a.dispatch("/auth/pack", {})
check("unknown auth path -> 400", st == 400)
secrets_seen = [x for x in logs if any(t in x for t in ("RT-", "MC-MSA", "MSA-AT", "DEV-CODE"))]
check("auth log has no tokens or device code", not secrets_seen, secrets_seen)

# ---------- 4. The relay itself on a temp port ----------
sys.argv = ["x"]
import msa1relay, websockets
from websockets.asyncio.server import serve
from websockets.asyncio.client import connect

async def relay_test():
    logf = os.path.join(HERE, "..", "work", "test-relay.log")
    os.makedirs(os.path.dirname(logf), exist_ok=True)
    msa1relay.LOG = open(logf, "w", encoding="utf8")
    m3 = Mock()
    msa1relay.CFG.update(allow={25599}, fwd_hosts=set(msa1relay.FWD_DEFAULT), origins=set(), auth=Auth("wispcraft", http=m3, clock=m3.now, log=msa1relay.log))
    async with serve(msa1relay.handler, "127.0.0.1", 18766, subprotocols=["socket-v1", "msa1-fwd-v1"], process_request=msa1relay.process_request):
        srv = await msa1relay.fwd_http_server(18767)
        async with connect("ws://127.0.0.1:18766/socket/", subprotocols=["socket-v1"]) as ws:
            # the vault's exact wire message
            await ws.send(json.dumps({"id": 1, "path": "/auth/device/start", "body": {}}))
            rep = json.loads(await ws.recv())
            check("relay RPC /auth/device/start", rep["id"] == 1 and rep["status"] == 200 and rep["body"]["userCode"] == "ABCD1234", rep)
            await ws.send(json.dumps({"id": 1, "path": "/lan/list", "body": {}}))
            rep = json.loads(await ws.recv())
            check("relay RPC non-auth -> 404", rep["status"] == 404)
            # Wisp: private address refused, loopback port not in --allow refused
            await ws.send(struct.pack("<BI", 1, 7) + struct.pack("<BH", 1, 25565) + b"192.168.1.10")
            f = await ws.recv()
            f = f if f[0] == 4 else await ws.recv()
            check("wisp private LAN host refused (0x48)", f[0] == 4 and f[5] == 0x48, f)
            await ws.send(struct.pack("<BI", 1, 8) + struct.pack("<BH", 1, 22) + b"127.0.0.1")
            f = await ws.recv()
            check("wisp loopback port outside --allow refused", f[0] == 4 and f[5] == 0x48, f)
        # forward allowlist (HTTP)
        async def post(obj, origin="null"):
            r, w = await asyncio.open_connection("127.0.0.1", 18767)
            b = json.dumps(obj).encode()
            w.write(b"POST /fwd HTTP/1.1\r\nHost: x\r\nOrigin: " + origin.encode() + b"\r\nContent-Type: application/json\r\nContent-Length: " + str(len(b)).encode() + b"\r\n\r\n" + b)
            await w.drain(); data = await r.read(); w.close()
            head, _, body = data.partition(b"\r\n\r\n")
            return int(head.split()[1]), head.decode(), json.loads(body or b"{}")
        st, head, body = await post({"method": "GET", "url": "https://example.com/"})
        check("forward: non-allowlisted host -> 403 forward_denied", st == 403 and body["error"] == "forward_denied", (st, body))
        st, head, body = await post({"method": "GET", "url": "http://plus.polyfrost.org/"})
        check("forward: plain http refused", st == 403)
        st, head, body = await post({"method": "GET", "url": "https://plus.polyfrost.org:8443/"})
        check("forward: other port refused", st == 403)
        st, head, body = await post({"method": "GET", "url": "https://sessionserver.mojang.com/x"}, origin="https://evil.example")
        check("forward: foreign web origin refused without CORS", st == 403 and "Access-Control-Allow-Origin" not in head, head)
        async with connect("ws://127.0.0.1:18766/fwd/ws", subprotocols=["msa1-fwd-v1"]) as fw:
            await fw.send(json.dumps({"url": "wss://example.com/socket", "headers": {"Authorization": "Bearer SECRET-TOKEN-X"}}))
            rep = json.loads(await fw.recv())
            check("ws forward: non-allowlisted host refused", rep["open"] is False and rep["status"] == 403, rep)
        srv.close()
    msa1relay.LOG.close()
    text = open(logf, encoding="utf8").read()
    check("relay log has no token, device code or body", not any(t in text for t in ("SECRET-TOKEN-X", "DEV-CODE", "RT-1", "ABCD1234")), text[-400:])

import struct
asyncio.run(relay_test())
print("\n%d FAIL" % len(FAILS) if FAILS else "\nALL PASS")
sys.exit(1 if FAILS else 0)
