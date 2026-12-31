"""PP2 relay checks (offline, mocked Mojang and Polyfrost): /auth/join raw mode over the real socket-v1 RPC,
and the allowlisted forward returning Polyfrost's status, content headers and body (no Set-Cookie, nothing logged)."""
import asyncio, base64, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
R = os.path.join(HERE, "..", "..", "MSA1-microsoft-login", "relay")
sys.path.insert(0, R); sys.path.insert(0, os.path.join(HERE, "..", "..", "MSA1-microsoft-login", "tools"))
import msa1auth, msa1relay
from websockets.asyncio.server import serve
from websockets.asyncio.client import connect

FAILS = []
def check(n, c, x=""):
    print(("ok   " if c else "FAIL ") + n + ("" if c else "  " + str(x)))
    c or FAILS.append(n)

SID = "AbCdEfGhIjKlMnOpQrStUvWxYzAbCdEf"
UUID = "0123456789abcdef0123456789abcdef"
joins = []
def mojang(method, url, headers, body, limit=None):
    if url == msa1auth.JOIN:
        j = json.loads(body); joins.append(j)
        return (204, b"") if j["accessToken"] == "MC-LIVE" else (403, json.dumps({"errorMessage": "Invalid token"}).encode())
    return 599, b"{}"
now = 1_000_000
acct = {"v": 1, "msa": {"refreshToken": "RT-X"}, "mc": {"accessToken": "MC-LIVE", "expiresAt": now + 3_600_000}, "profile": {"id": UUID, "name": "JJsRealName"}}
a = msa1auth.Auth(http=mojang, clock=lambda: now)
st, b = a.dispatch("/auth/join", {"account": acct, "serverId": SID, "raw": True, "selectedProfile": UUID})
check("raw join: 200, joined, rotated blob back", st == 200 and b.get("joined") is True and b["account"] == acct, (st, b))
check("raw join: sessionserver got the serverId as given + the account's token and id", joins[-1] == {"accessToken": "MC-LIVE", "selectedProfile": UUID, "serverId": SID}, joins[-1])
st, b = a.dispatch("/auth/join", {"account": acct, "serverId": SID, "raw": True, "selectedProfile": "ffffffffffffffffffffffffffffffff"})
check("raw join: other profile -> 403 profile_mismatch", st == 403 and b["error"] == "profile_mismatch", b)
st, b = a.dispatch("/auth/join", {"account": acct, "serverId": "bad id!", "raw": True})
check("raw join: bad serverId -> 400", st == 400, b)
bad = dict(acct, mc={"accessToken": "MC-DEAD", "expiresAt": now + 3_600_000})
st, b = a.dispatch("/auth/join", {"account": bad, "serverId": SID, "raw": True})
check("raw join: Mojang 403 -> 403 join_failed with its message", st == 403 and b["error"] == "join_failed" and "Invalid token" in b["message"], (st, b))
st, b = a.dispatch("/auth/join", {"serverId": SID, "raw": True})
check("raw join: no account -> 401 reauth_required", st == 401 and b["error"] == "reauth_required", b)

seen = []
def polyfrost(method, url, headers, body):
    seen.append((method, url, dict(headers), body))
    return 200, json.dumps({"token": "PP-API-TOKEN"}).encode(), [("Content-Type", "application/json"), ("Set-Cookie", "sid=SECRET-COOKIE"), ("X-Internal", "1")]
msa1relay.FORWARD_HTTP = polyfrost

async def main():
    logf = os.path.join(HERE, "..", "work", "test_pp2-relay.log")
    msa1relay.LOG = open(logf, "w", encoding="utf8")
    msa1relay.CFG.update(allow={25599}, fwd_hosts=set(msa1relay.FWD_DEFAULT), origins=set(), auth=a)
    async with serve(msa1relay.handler, "127.0.0.1", 18866, subprotocols=["socket-v1"], process_request=msa1relay.process_request):
        srv = await msa1relay.fwd_http_server(18867)
        async with connect("ws://127.0.0.1:18866/socket/", subprotocols=["socket-v1"]) as ws:
            # the vault's exact wire form after recipe 360 (fi injects the account)
            await ws.send(json.dumps({"id": 1, "path": "/auth/join", "body": {"serverId": SID, "raw": True, "selectedProfile": UUID, "account": acct}}))
            rep = json.loads(await ws.recv())
            check("relay RPC /auth/join raw -> 200 joined", rep["id"] == 1 and rep["status"] == 200 and rep["body"]["joined"] is True, rep)
        async def post(obj):
            r, w = await asyncio.open_connection("127.0.0.1", 18867)
            b = json.dumps(obj).encode()
            w.write(b"POST /fwd HTTP/1.1\r\nHost: x\r\nOrigin: null\r\nContent-Type: application/json\r\nContent-Length: %d\r\n\r\n" % len(b) + b)
            await w.drain(); d = await r.read(); w.close()
            head, _, body = d.partition(b"\r\n\r\n"); return int(head.split()[1]), head.decode(), json.loads(body)
        for host in ("plus.polyfrost.org", "data-v2.polyfrost.org", "polyfrost.org"):
            st, head, j = await post({"method": "POST", "url": "https://%s/account/login?username=JJsRealName&serverId=%s" % (host, SID),
                                      "headers": {"authorization": "Bearer OLD-TOKEN", "content-type": "application/json", "cookie": "a=b", "origin": "null"},
                                      "bodyB64": base64.b64encode(b"{}").decode()})
            check("forward %s -> status 200 + content-type, no Set-Cookie, CORS for null" % host,
                  st == 200 and j["status"] == 200 and j["headers"] == {"content-type": "application/json"}
                  and base64.b64decode(j["bodyB64"]) == b'{"token": "PP-API-TOKEN"}' and "Access-Control-Allow-Origin: null" in head, (st, j))
        m, url, h, body = seen[-1]
        check("forward sends Authorization and body, drops Cookie/Origin", h.get("authorization") == "Bearer OLD-TOKEN" and "cookie" not in h and "origin" not in h and body == b"{}", h)
        st, head, j = await post({"method": "GET", "url": "https://polyfrost.org.evil.example/x"})
        check("forward: look-alike host refused", st == 403)
        srv.close()
    msa1relay.LOG.close()
    t = open(logf, encoding="utf8").read()
    check("relay log: no token, cookie, query or serverId", not any(s in t for s in ("MC-LIVE", "OLD-TOKEN", "PP-API-TOKEN", "SECRET-COOKIE", SID, "JJsRealName")), t)

asyncio.run(main())
print("\n%d FAIL" % len(FAILS) if FAILS else "\nALL PASS")
sys.exit(1 if FAILS else 0)
