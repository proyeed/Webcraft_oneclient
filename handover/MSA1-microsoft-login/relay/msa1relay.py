"""MSA1 local relay for Webcraft: Microsoft sign-in, online-mode server traffic, and an allowlisted forward.

Run (from this folder):  python msa1relay.py            -> ws://127.0.0.1:8766/socket/
Bound to 127.0.0.1 only. Built on M1's m1relay.py framing (work\\webcraft-M1\\relay), which it does not replace:
M1's relay keeps 8765 for the test harness.

What the page sees (same contract as Webcraft's Relays screen and vault expect, see HANDOVER.md):
- GET  /health                -> {"ok": true, "webrtc": false, "name": ..., "auth": true}
- POST /rtc/offer             -> 404, so the carrier uses the WebSocket
- WS   /socket/  subprotocol "socket-v1"
    text   = {id, path, body}: "/auth/*" goes to msa1auth.Auth (stateless sign-in); others -> 404
    binary = Wisp v1: [type u8][stream u32 LE][payload]; 1 CONNECT [1=TCP][port u16 LE][host], 2 DATA, 3 CONTINUE, 4 CLOSE
             CONNECT reaches public hosts (online servers) and 127.0.0.1 on --allow ports; private ranges are refused.
- /auth/join with {"raw": true, "serverId", "selectedProfile"} (PP2): a mod's own session join with its serverId as given.
- Forward for mods (FORWARD CONTRACT in MSA1 HANDOVER.md section 5, PP2 section 4), only to --forward-host (default:
  sessionserver.mojang.com, api.minecraftservices.com, plus.polyfrost.org, data-v2.polyfrost.org, polyfrost.org),
  https/wss only. Replies keep the upstream content headers (content-type, cache-control, ...), never Set-Cookie:
    POST /fwd     {"method","url","headers":{..},"bodyB64"} -> {"status","headers":{..},"bodyB64"} (relay answers with CORS)
    WS   /fwd/ws  subprotocol "msa1-fwd-v1"; first text {"url","headers":{..}} -> {"open":true,"status":101} or
                  {"open":false,"status":N,"message":..}; then text/binary frames are piped both ways.
  Any other host gets 403 and no CORS opening. Only pages with Origin null (file://) or localhost may use it
  (--allow-origin adds more).

Logging: method, host, path without query, status and byte counts only. Bodies, headers, query strings, RPC bodies
and tokens are never logged.
"""
import argparse, asyncio, base64, ipaddress, json, socket, struct, sys, time, urllib.parse, os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import msa1auth

import websockets
from websockets.asyncio.server import serve
from websockets.asyncio.client import connect as ws_connect
from websockets.http11 import Response
from websockets.datastructures import Headers

LOG = None
STATS = {"conns": 0, "streams": 0, "up": 0, "down": 0, "rpc": 0, "fwd": 0}
CFG = {}
# PP2 added NET1's other CORS-blocked Polyfrost hosts: data-v2 (ToS, bad-mods) and polyfrost.org (news rss).
FWD_DEFAULT = ["sessionserver.mojang.com", "api.minecraftservices.com", "plus.polyfrost.org",
               "data-v2.polyfrost.org", "polyfrost.org"]
HOP = {"host", "connection", "content-length", "transfer-encoding", "upgrade", "keep-alive", "te", "trailer",
       "proxy-authorization", "proxy-connection", "origin", "referer", "cookie", "accept-encoding"}


def log(*a):
    line = time.strftime("%H:%M:%S") + " " + " ".join(str(x) for x in a)
    print(line, flush=True)
    if LOG:
        LOG.write(line + "\n"); LOG.flush()


def frame(t, sid, payload=b""):
    return struct.pack("<BI", t, sid) + payload


def cors_headers(origin):
    return [("Access-Control-Allow-Origin", origin or "*"), ("Vary", "Origin"), ("Cache-Control", "no-store"),
            ("Access-Control-Allow-Methods", "GET, POST, OPTIONS"),
            ("Access-Control-Allow-Headers", "content-type,x-relay-key,x-socket-protocol")]


def http(status, body, origin="*", ctype="application/json", cors=True):
    b = body.encode() if isinstance(body, str) else body
    h = [("Content-Type", ctype), ("Content-Length", str(len(b)))]
    h += cors_headers(origin) if cors else [("Cache-Control", "no-store")]
    return Response(status, "OK" if status < 400 else "ERR", Headers(h), b)


def origin_ok(origin):
    if origin in (None, "", "null"):
        return True
    try:
        host = urllib.parse.urlsplit(origin).hostname or ""
    except Exception:
        return False
    return host in ("localhost", "127.0.0.1", "::1") or origin in CFG["origins"]


def forward_target(url, schemes):
    """(ok, parsed or reason). Only allowlisted hosts on the default port, https/wss."""
    try:
        u = urllib.parse.urlsplit(url)
    except Exception:
        return False, "bad url"
    if u.scheme not in schemes:
        return False, "scheme not allowed"
    host = (u.hostname or "").lower()
    if host not in CFG["fwd_hosts"]:
        return False, "host not in the forward allowlist"
    if u.port not in (None, 443) or u.username or u.password:
        return False, "port or userinfo not allowed"
    return True, u


def is_public(host):
    try:
        infos = socket.getaddrinfo(host, None)
    except Exception:
        return False, None
    addrs = [ipaddress.ip_address(i[4][0]) for i in infos]
    pub = bool(addrs) and all(a.is_global for a in addrs)
    return pub, str(addrs[0]) if addrs else None


def do_forward(req):
    """Blocking HTTP forward (run in a thread). req is the parsed /fwd JSON."""
    ok, u = forward_target(str(req.get("url") or ""), ("https",))
    if not ok:
        return 403, {"error": "forward_denied", "message": u}
    method = str(req.get("method") or "GET").upper()
    if method not in ("GET", "POST", "PUT", "PATCH", "DELETE", "HEAD"):
        return 400, {"error": "bad_method", "message": "method not allowed"}
    headers = {str(k): str(v) for k, v in (req.get("headers") or {}).items() if str(k).lower() not in HOP}
    headers.setdefault("User-Agent", "Webcraft-MSA1-relay")
    body = base64.b64decode(req["bodyB64"]) if req.get("bodyB64") else None
    st, data, rh = FORWARD_HTTP(method, urllib.parse.urlunsplit(u), headers, body)
    log(f"FWD {method} {u.hostname}{u.path} -> {st} ({len(data)} B)")
    keep = {k.lower(): v for k, v in rh if k.lower() in RESP_KEEP}
    return 200, {"status": st, "headers": keep, "bodyB64": base64.b64encode(data).decode()}


RESP_KEEP = {"content-type", "content-language", "cache-control", "etag", "last-modified", "date", "expires",
             "retry-after", "www-authenticate", "x-ratelimit-limit", "x-ratelimit-remaining", "x-ratelimit-reset"}


def urllib_forward(method, url, headers, body, limit=8 * 1024 * 1024):
    """(status, bytes, [(name, value)]). No redirects, no cookies kept; Set-Cookie is never passed back."""
    import urllib.request, urllib.error
    class NoRedirect(urllib.request.HTTPRedirectHandler):
        def redirect_request(self, *a, **k): return None
    req = urllib.request.Request(url, data=body, method=method, headers=headers)
    try:
        with urllib.request.build_opener(NoRedirect).open(req, timeout=20) as r:
            return r.status, r.read(limit), list(r.headers.items())
    except urllib.error.HTTPError as e:
        return e.code, e.read(limit), list(e.headers.items()) if e.headers else []
    except Exception as e:
        return 502, json.dumps({"error": "upstream_unavailable", "message": type(e).__name__}).encode(), [("Content-Type", "application/json")]


FORWARD_HTTP = urllib_forward  # tools\test_pp2.py swaps in a mock


def process_request(conn, req):
    path = req.path.split("?")[0]
    origin = req.headers.get("Origin")
    if path.rstrip("/") == "/health":
        return http(200, json.dumps({"ok": True, "webrtc": False, "name": "MSA1 local relay", "auth": True,
                                     "forward": sorted(CFG["fwd_hosts"])}), origin or "*")
    if path.startswith("/rtc/"):
        return http(404, '{"error":"no_webrtc"}', origin or "*")
    if path.rstrip("/") in ("/socket", "/fwd/ws") and req.headers.get("Upgrade", "").lower() == "websocket":
        if path.startswith("/fwd") and not origin_ok(origin):
            log("FWD-WS refused origin", origin)
            return http(403, '{"error":"origin_denied"}', cors=False)
        return None
    if path.rstrip("/") == "/fwd":
        # POST bodies are read in handle_fwd_http (process_request cannot read bodies in websockets' server).
        return http(405, '{"error":"use_post_fwd","message":"POST /fwd is served on --http-port"}', origin or "*")
    return http(404, '{"error":"not_found"}', origin or "*")


async def fwd_ws(ws):
    """WebSocket forward: first text message names the target and headers (e.g. Authorization)."""
    try:
        first = await asyncio.wait_for(ws.recv(), 15)
        req = json.loads(first)
    except Exception:
        await ws.send(json.dumps({"open": False, "status": 400, "message": "first message must be {url, headers}"}))
        return await ws.close()
    ok, u = forward_target(str(req.get("url") or ""), ("wss",))
    if not ok:
        log("FWD-WS denied")
        await ws.send(json.dumps({"open": False, "status": 403, "message": u}))
        return await ws.close()
    headers = {str(k): str(v) for k, v in (req.get("headers") or {}).items() if str(k).lower() not in HOP and not str(k).lower().startswith("sec-websocket")}
    STATS["fwd"] += 1
    try:
        up = await ws_connect(urllib.parse.urlunsplit(u), additional_headers=headers, open_timeout=15,
                              max_size=4 * 1024 * 1024, ping_interval=20, compression=None)
    except websockets.InvalidStatus as e:
        st = e.response.status_code
        log(f"FWD-WS {u.hostname}{u.path} -> {st}")
        await ws.send(json.dumps({"open": False, "status": st, "message": (e.response.body or b"")[:200].decode("utf8", "replace")}))
        return await ws.close()
    except Exception as e:
        log(f"FWD-WS {u.hostname}{u.path} failed {type(e).__name__}")
        await ws.send(json.dumps({"open": False, "status": 502, "message": type(e).__name__}))
        return await ws.close()
    log(f"FWD-WS {u.hostname}{u.path} -> 101")
    await ws.send(json.dumps({"open": True, "status": 101}))

    async def pipe(a, b):
        try:
            async for m in a:
                await b.send(m)
        except Exception:
            pass
        finally:
            await b.close()
    await asyncio.gather(pipe(ws, up), pipe(up, ws))


async def handler(ws):
    path = ws.request.path.split("?")[0]
    if path.startswith("/fwd"):
        return await fwd_ws(ws)
    STATS["conns"] += 1
    cid = STATS["conns"]
    log(f"ws#{cid} open path={path} proto={ws.subprotocol}")
    streams = {}
    sendq = asyncio.Lock()
    loop = asyncio.get_running_loop()

    async def send(b):
        async with sendq:
            await ws.send(b)

    async def rpc(r):
        p = str(r.get("path") or "")
        if p.startswith("/auth/"):
            st, body = await loop.run_in_executor(None, CFG["auth"].dispatch, p, r.get("body"))
        else:
            st, body = 404, {"error": "not_supported", "message": "MSA1 relay has no " + p[:60]}
        log(f"ws#{cid} RPC {p[:60]} -> {st}")  # never the body
        await send(json.dumps({"id": r.get("id"), "status": st, "body": body}))

    async def pump(sid, reader):
        n = 0; reason = 2
        try:
            while True:
                d = await reader.read(65536)
                if not d: break
                STATS["down"] += len(d)
                for i in range(0, len(d), 16000):
                    await send(frame(2, sid, d[i:i + 16000]))
                n += len(d)
        except Exception as e:
            log(f"ws#{cid} s{sid} read error {type(e).__name__}"); reason = 3
        if streams.pop(sid, None) is not None:
            log(f"ws#{cid} s{sid} closed by server after {n} B down")
            try: await send(frame(4, sid, bytes([reason])))
            except Exception: pass

    async def open_stream(sid, host, port):
        h = host.strip("[]").lower()
        if h in ("127.0.0.1", "localhost", "::1"):
            ok, target = port in CFG["allow"], "127.0.0.1"
        else:
            # connect to the address that was checked, so a second DNS answer cannot point inside the LAN
            ok, target = await loop.run_in_executor(None, is_public, h)
        log(f"ws#{cid} s{sid} CONNECT {host}:{port} -> {'ok' if ok else 'BLOCKED'}")
        if not ok:
            return await send(frame(4, sid, bytes([0x48])))
        try:
            reader, writer = await asyncio.wait_for(asyncio.open_connection(target, port), 15)
        except Exception as e:
            log(f"ws#{cid} s{sid} connect failed {type(e).__name__}")
            return await send(frame(4, sid, bytes([0x42])))
        STATS["streams"] += 1
        streams[sid] = writer
        await send(frame(3, sid, struct.pack("<I", 128)))
        asyncio.ensure_future(pump(sid, reader))

    first = True
    try:
        async for msg in ws:
            if isinstance(msg, str):
                STATS["rpc"] += 1
                try: r = json.loads(msg)
                except Exception: continue
                if isinstance(r, dict):
                    asyncio.ensure_future(rpc(r))
                continue
            if first:
                first = False
                await send(frame(3, 0, struct.pack("<I", 128)))
            if len(msg) < 5: continue
            t, sid = struct.unpack_from("<BI", msg)
            p = msg[5:]
            if t == 1:
                stype, port = struct.unpack_from("<BH", p)
                if stype != 1:
                    await send(frame(4, sid, bytes([0x41]))); continue
                await open_stream(sid, p[3:].decode("utf8", "replace"), port)
            elif t == 2:
                w = streams.get(sid)
                if w:
                    STATS["up"] += len(p); w.write(p); await w.drain()
            elif t == 4:
                w = streams.pop(sid, None)
                if w: w.close()
    except websockets.ConnectionClosed:
        pass
    finally:
        for w in streams.values(): w.close()
        log(f"ws#{cid} end")


async def fwd_http_server(port):
    """Plain HTTP POST /fwd on its own port (websockets' server cannot read POST bodies)."""
    async def serve_one(reader, writer):
        try:
            head = await asyncio.wait_for(reader.readuntil(b"\r\n\r\n"), 15)
            lines = head.decode("latin-1").split("\r\n")
            method, target = lines[0].split(" ")[:2]
            hdr = {l.split(":", 1)[0].strip().lower(): l.split(":", 1)[1].strip() for l in lines[1:] if ":" in l}
            origin = hdr.get("origin")
            def reply(st, obj, cors=True):
                b = json.dumps(obj).encode()
                h = [("Content-Type", "application/json"), ("Content-Length", str(len(b)))]
                if cors: h += cors_headers(origin)
                writer.write(("HTTP/1.1 %d X\r\n" % st + "".join("%s: %s\r\n" % kv for kv in h) + "Connection: close\r\n\r\n").encode() + b)
            if not origin_ok(origin):
                reply(403, {"error": "origin_denied"}, cors=False)
            elif method == "OPTIONS":
                reply(204, {})
            elif method == "POST" and target.split("?")[0].rstrip("/") == "/fwd":
                n = int(hdr.get("content-length") or 0)
                if n > 8 * 1024 * 1024: raise ValueError("too large")
                req = json.loads(await reader.readexactly(n))
                STATS["fwd"] += 1
                st, obj = await asyncio.get_running_loop().run_in_executor(None, do_forward, req)
                reply(st, obj)
            else:
                reply(404, {"error": "not_found"})
            await writer.drain()
        except Exception as e:
            log("FWD http error", type(e).__name__)
        finally:
            writer.close()
    return await asyncio.start_server(serve_one, "127.0.0.1", port)


async def main():
    global LOG
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=8766)
    ap.add_argument("--http-port", type=int, default=8767, help="POST /fwd")
    ap.add_argument("--allow", type=int, nargs="*", default=[25599], help="127.0.0.1 ports Wisp may reach")
    ap.add_argument("--flow", choices=sorted(msa1auth.CLIENTS), default="wispcraft")
    ap.add_argument("--forward-host", action="append", default=[], help="add a host to the forward allowlist")
    ap.add_argument("--allow-origin", action="append", default=[])
    ap.add_argument("--log", default="msa1relay.log")
    a = ap.parse_args()
    LOG = open(a.log, "a", encoding="utf8")
    CFG.update(allow=set(a.allow), fwd_hosts={h.lower() for h in FWD_DEFAULT + a.forward_host},
               origins=set(a.allow_origin), auth=msa1auth.Auth(a.flow, log=log))
    srv = await fwd_http_server(a.http_port)
    async with serve(handler, "127.0.0.1", a.port, subprotocols=["socket-v1", "msa1-fwd-v1"],
                     process_request=process_request, max_size=4 * 1024 * 1024, ping_interval=None, compression=None):
        log(f"MSA1 relay ws://127.0.0.1:{a.port}/socket/ (flow {a.flow}), forward http://127.0.0.1:{a.http_port}/fwd "
            f"and ws://127.0.0.1:{a.port}/fwd/ws to {sorted(CFG['fwd_hosts'])}")
        while True:
            await asyncio.sleep(60)
            log("STATS", json.dumps(STATS))

if __name__ == "__main__":
    asyncio.run(main())
