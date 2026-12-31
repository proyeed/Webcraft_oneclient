// PX1 offline harness: exercises the Worker running in local workerd.
// usage: KiroCrew.exe (ELECTRON_RUN_AS_NODE=1) tworker.mjs <base http://127.0.0.1:port> real|mock [--no-device]
import crypto from "node:crypto";
const base = process.argv[2], mode = process.argv[3], noDevice = process.argv.includes("--no-device");
const KEY = "px1-local-test-key-0123456789abcdef";
const wsBase = base.replace(/^http/, "ws");
let pass = 0, fail = 0;
const ok = (c, m) => { if (c) { pass++; console.log("ok   " + m); } else { fail++; console.log("FAIL " + m); } };

async function post(path, obj, headers = {}) {
  const r = await fetch(base + path, { method: "POST", headers: Object.assign({ "Content-Type": "application/json", Origin: "null", "x-relay-key": KEY }, headers), body: JSON.stringify(obj) });
  let j = null; try { j = await r.json(); } catch {}
  return { r, j };
}
const fwd = (req, h) => post("/fwd", req, h);
function wsOpen(url, proto) {
  return new Promise(res => {
    const ws = new WebSocket(url, proto);
    ws.binaryType = "arraybuffer";
    const q = [], waiters = [];
    ws.onmessage = e => { const w = waiters.shift(); w ? w(e.data) : q.push(e.data); };
    ws.onopen = () => res({ ws, next: (ms = 15000) => q.length ? Promise.resolve(q.shift()) : new Promise(r2 => { const t = setTimeout(() => r2(null), ms); waiters.push(d => { clearTimeout(t); r2(d); }); }) });
    ws.onerror = () => res(null);
  });
}
async function rpc(sock, path, body) { sock.ws.send(JSON.stringify({ id: 1, path, body })); const d = await sock.next(30000); return d ? JSON.parse(d) : null; }

/* ---------------- common to both modes: gate, CORS, allowlist */
{
  const h = await fetch(base + "/health"); ok(h.status === 200 && (await h.json()).ok === true, "GET /health 200 without key");
  const a = await fetch(base + "/fwd", { method: "POST", headers: { Origin: "null" }, body: "{}" });
  ok(a.status === 401, "POST /fwd without key -> 401");
  const b = await fwd({ url: "https://data-v2.polyfrost.org/x" }, { "x-relay-key": KEY.slice(0, -1) + "X" });
  ok(b.r.status === 401, "POST /fwd with a wrong key -> 401");
  const c = await fetch(base + "/fwd", { method: "POST", headers: { Origin: "https://evil.example", "x-relay-key": KEY }, body: "{}" });
  ok(c.status === 403 && !c.headers.get("access-control-allow-origin"), "foreign Origin -> 403 with no CORS header");
  const d = await fetch(base + "/fwd", { method: "OPTIONS", headers: { Origin: "null", "Access-Control-Request-Method": "POST", "Access-Control-Request-Headers": "content-type,x-relay-key" } });
  ok(d.status === 204 && d.headers.get("access-control-allow-origin") === "null" && /x-relay-key/.test(d.headers.get("access-control-allow-headers")), "preflight from the file:// page (Origin null) -> 204, ACAO null, x-relay-key allowed");
  for (const [u, why] of [["https://example.com/", "host off the list"], ["https://status.polyfrost.org/index.json", "Polyfrost host not on the list"],
    ["https://sessionserver.mojang.com/session/minecraft/join", "auth host not forwardable"], ["http://plus.polyfrost.org/cosmetics", "plain http"],
    ["https://plus.polyfrost.org:8443/cosmetics", "other port"], ["https://user:pw@plus.polyfrost.org/cosmetics", "userinfo"],
    ["https://plus.polyfrost.org.evil.example/", "look-alike host"], ["https://127.0.0.1/", "IP address"]]) {
    const r = await fwd({ method: "GET", url: u });
    ok(r.r.status === 403 && r.j && r.j.error === "forward_denied", `/fwd ${why} (${u}) -> 403 forward_denied`);
  }
  const bad = await wsOpen(wsBase + "/socket/?token=wrong", "socket-v1");
  ok(bad === null, "WS /socket/ with a wrong token is refused at the handshake");
  const bad2 = await wsOpen(wsBase + "/fwd/ws", "msa1-fwd-v1");
  ok(bad2 === null, "WS /fwd/ws without a token is refused at the handshake");
  const ev = await wsOpen(wsBase + "/fwd/ws?token=" + KEY, "msa1-fwd-v1");
  ev.ws.send(JSON.stringify({ url: "wss://evil.example/socket", headers: {} }));
  const evr = JSON.parse(await ev.next());
  ok(evr.open === false && evr.status === 403, "/fwd/ws to a host off the list -> {open:false, status:403}");
  const s = await wsOpen(wsBase + "/socket/?token=" + KEY + "&transport=websocket", "socket-v1");
  ok(s && s.ws.protocol === "socket-v1", "WS /socket/ with the key opens, subprotocol socket-v1");
  const hl = await rpc(s, "/auth/health", {});
  ok(hl && hl.id === 1 && hl.status === 200 && hl.body.contract === 2 && hl.body.stateless === true, "RPC /auth/health -> 200 contract 2, stateless");
  const bp = await rpc(s, "/relay/whatever", {});
  ok(bp.status === 404, "RPC outside /auth/ -> 404");
  const bp2 = await rpc(s, "/auth/../fwd", {});
  ok(bp2.status === 400 && bp2.body.error === "bad_path", "RPC /auth/<unknown> -> 400 bad_path");
  const nj = await rpc(s, "/auth/join", { serverId: "abc", raw: true });
  ok(nj.status === 401 && nj.body.error === "reauth_required", "RPC /auth/join without an account -> 401 reauth_required");
  s.ws.send(new Uint8Array([1, 7, 0, 0, 0, 1, 0xdd, 0x63, ...new TextEncoder().encode("example.com")]));
  const c1 = new Uint8Array(await s.next()), c2 = new Uint8Array(await s.next());
  ok(c1[0] === 3 && c2[0] === 4 && c2[1] === 7 && c2[5] === 0x48, "Wisp CONNECT (game TCP) -> CLOSE 0x48: the Worker carries no TCP");
  s.ws.close();

  if (mode === "real") {
    const t = await fwd({ method: "GET", url: "https://data-v2.polyfrost.org/oneclient/tos.json", headers: { Accept: "application/json", Cookie: "x=1" } });
    const tos = t.j && JSON.parse(Buffer.from(t.j.bodyB64, "base64").toString("utf8"));
    ok(t.r.status === 200 && t.r.headers.get("access-control-allow-origin") === "null" && t.j.status === 200 && tos && typeof tos.version === "number",
      `REAL /fwd GET data-v2 tos.json -> 200 with ACAO null, ToS version ${tos && tos.version}, ${t.j && Buffer.from(t.j.bodyB64, "base64").length} bytes`);
    ok(!("set-cookie" in (t.j.headers || {})), "REAL forward reply carries no Set-Cookie");
    const co = await fwd({ method: "GET", url: "https://plus.polyfrost.org/cosmetics" });
    ok(co.j && co.j.status === 200 && Buffer.from(co.j.bodyB64, "base64").length > 1000, `REAL /fwd GET plus.polyfrost.org/cosmetics -> ${co.j && co.j.status} (${co.j && Buffer.from(co.j.bodyB64, "base64").length} bytes)`);
    const lg = await fwd({ method: "POST", url: "https://plus.polyfrost.org/account/login?username=PX1test&server_id=px1test", headers: { "Content-Type": "application/json" }, bodyB64: Buffer.from("{}").toString("base64") });
    const lgt = lg.j && Buffer.from(lg.j.bodyB64, "base64").toString();
    ok(lg.j && lg.j.status === 401 && /sessionserver authentication/i.test(lgt), `REAL /fwd POST account/login (no Mojang join) -> ${lg.j && lg.j.status} "${lgt}"`);
    const rss = await fwd({ method: "GET", url: "https://polyfrost.org/rss.xml" });
    ok(rss.j && rss.j.status === 200, `REAL /fwd GET polyfrost.org/rss.xml -> ${rss.j && rss.j.status}`);
    for (const [hdr, want] of [[{}, /missing/], [{ Authorization: "Bearer px1-not-a-real-token" }, /invalid/]]) {
      const w = await wsOpen(wsBase + "/fwd/ws?token=" + KEY, "msa1-fwd-v1");
      w.ws.send(JSON.stringify({ url: "wss://plus.polyfrost.org/websocket", headers: Object.assign({ "Sec-WebSocket-Key": "x", Host: "evil" }, hdr) }));
      const r = JSON.parse(await w.next(20000));
      ok(r.open === false && r.status === 401 && want.test(r.message),
        `REAL /fwd/ws wss://plus.polyfrost.org/websocket ${hdr.Authorization ? "with Authorization" : "without Authorization"} -> open:false ${r.status} "${r.message}" (the header reaches Polyfrost)`);
    }
    if (!noDevice) {
      const s2 = await wsOpen(wsBase + "/socket/?token=" + KEY, "socket-v1");
      const st = await rpc(s2, "/auth/device/start", {});
      ok(st.status === 200 && /^[A-Z0-9]{6,12}$/.test(st.body.userCode || "") && st.body.deviceCode && /microsoft\.com\/link/.test(st.body.verificationUri),
        `REAL RPC /auth/device/start -> 200, Microsoft gave a user code (${(st.body.userCode || "").length} chars) and ${st.body.verificationUri}; nobody entered it`);
      const pl = await rpc(s2, "/auth/device/poll", { deviceCode: st.body.deviceCode });
      ok(pl.status === 200 && pl.body.status === "pending", `REAL RPC /auth/device/poll right after -> ${pl.status} ${JSON.stringify(pl.body)}`);
      s2.ws.close();
    }
  }

  if (mode === "mock") {
    const s3 = await wsOpen(wsBase + "/socket/?token=" + KEY, "socket-v1");
    const st = await rpc(s3, "/auth/device/start", {});
    ok(st.status === 200 && st.body.userCode === "ABCD1234" && st.body.verificationUriComplete === "https://www.microsoft.com/link?otc=ABCD1234", "MOCK device/start -> user code + link");
    const pend = await rpc(s3, "/auth/device/poll", { deviceCode: "DC-pending" });
    ok(pend.status === 200 && pend.body.status === "pending", "MOCK device/poll while waiting -> pending");
    const done = await rpc(s3, "/auth/device/poll", { deviceCode: "DC-good" });
    const acct = done.body.account;
    ok(done.status === 200 && done.body.status === "ok" && acct.v === 1 && acct.msa.refreshToken === "RT-1" && acct.mc.accessToken === "MC-1" && done.body.profile.name === "JJtest",
      "MOCK device/poll after sign-in -> MS token -> Xbox Live -> XSTS -> login_with_xbox -> profile; account blob v1 back to the page");
    const ses = await rpc(s3, "/auth/session", { account: acct });
    ok(ses.status === 200 && ses.body.refreshed === false, "MOCK /auth/session with a fresh blob -> not refreshed");
    const old = JSON.parse(JSON.stringify(acct)); old.mc.expiresAt = 1;
    const ses2 = await rpc(s3, "/auth/session", { account: old });
    ok(ses2.status === 200 && ses2.body.refreshed === true && ses2.body.account.msa.refreshToken === "RT-2", "MOCK /auth/session with an expired MC token -> refresh_token grant, rotated blob");
    const jr = await rpc(s3, "/auth/join", { raw: true, serverId: "aBcDeFgHiJkLmNoPqRsTuVwXyZaBcDeF", selectedProfile: "01234567-89ab-cdef-0123-456789abcdef", account: acct });
    ok(jr.status === 200 && jr.body.joined === true, "MOCK raw /auth/join (PolyPlus's own serverId) -> joined at sessionserver");
    const jm = await rpc(s3, "/auth/join", { raw: true, serverId: "abc", selectedProfile: "ffffffffffffffffffffffffffffffff", account: acct });
    ok(jm.status === 403 && jm.body.error === "profile_mismatch", "MOCK raw join for another profile -> 403 profile_mismatch");
    const jb = await rpc(s3, "/auth/join", { raw: true, serverId: "bad id!", account: acct });
    ok(jb.status === 400, "MOCK raw join with a malformed serverId -> 400");
    const { publicKey, privateKey } = crypto.generateKeyPairSync("rsa", { modulusLength: 1024 });
    const der = publicKey.export({ type: "spki", format: "der" });
    const vt = crypto.randomBytes(4);
    const jk = await rpc(s3, "/auth/join", { serverId: "", publicKey: der.toString("base64"), verifyToken: vt.toString("base64"), account: acct });
    const secret = Buffer.from(jk.body.sharedSecret || "", "base64");
    const decS = crypto.privateDecrypt({ key: privateKey, padding: crypto.constants.RSA_PKCS1_PADDING }, Buffer.from(jk.body.encryptedSharedSecret, "base64"));
    const decV = crypto.privateDecrypt({ key: privateKey, padding: crypto.constants.RSA_PKCS1_PADDING }, Buffer.from(jk.body.encryptedVerifyToken, "base64"));
    const dig = crypto.createHash("sha1").update(Buffer.from("", "latin1")).update(secret).update(der).digest();
    const hash = (b => { let n = BigInt("0x" + b.toString("hex")); if (b[0] & 0x80) n -= 1n << BigInt(b.length * 8); return n < 0n ? "-" + (-n).toString(16) : n.toString(16); })(dig);
    ok(jk.status === 200 && secret.length === 16 && decS.equals(secret) && decV.equals(vt) && jk.body.serverIdHash === hash,
      "MOCK online-mode /auth/join: RSA PKCS#1 secret and verify token decrypt with the server key, Minecraft server hash matches Node's");
    const ce = await rpc(s3, "/auth/certificates", { account: acct });
    ok(ce.status === 200 && ce.body.publicKey === "PUB" && ce.body.publicKeySignatureV2 === "SIG", "MOCK /auth/certificates -> chat-signing keys");
    const sk = await rpc(s3, "/auth/skin", { account: acct });
    ok(sk.status === 200 && Buffer.from(sk.body.skinPng, "base64")[1] === 0x50 && sk.body.model === "classic", "MOCK /auth/skin -> PNG from textures.minecraft.net");
    s3.ws.close();
    const m = await fwd({ method: "POST", url: "https://plus.polyfrost.org/account/mods", headers: { Authorization: "Bearer PP-good", Cookie: "c=1", Origin: "x", "Content-Type": "application/json" }, bodyB64: Buffer.from('{"a":1}').toString("base64") });
    const mt = Buffer.from(m.j.bodyB64, "base64").toString();
    ok(m.j.status === 200 && /auth=Bearer PP-good/.test(mt) && /cookie=-/.test(mt) && /body=\{"a":1\}/.test(mt) && !m.j.headers["set-cookie"] && m.j.headers.etag === "e1",
      "MOCK /fwd POST: Authorization and body reach Polyfrost, Cookie dropped, Set-Cookie not returned, ETag kept");
    const w = await wsOpen(wsBase + "/fwd/ws?token=" + KEY, "msa1-fwd-v1");
    w.ws.send(JSON.stringify({ url: "wss://plus.polyfrost.org/websocket", headers: { Authorization: "Bearer PP-good" } }));
    const o = JSON.parse(await w.next());
    const hello = await w.next();
    w.ws.send("ping-text"); const e1 = await w.next();
    w.ws.send(new Uint8Array([1, 2, 3])); const e2 = new Uint8Array(await w.next());
    ok(o.open === true && o.status === 101 && hello === '{"type":"hello"}' && e1 === "echo:ping-text" && e2.join() === "1,2,3",
      "MOCK /fwd/ws with Authorization -> {open:true,101}; server text, page text and binary frames piped both ways");
    w.ws.close();
  }
}
console.log(`tworker ${mode}: ${pass} ok, ${fail} FAIL` + (fail ? "" : ", ALL PASS"));
process.exit(fail ? 1 : 0);
