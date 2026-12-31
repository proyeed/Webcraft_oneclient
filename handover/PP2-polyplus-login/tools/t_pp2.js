// t_pp2: offline test of PP2's inserted code, cut from a BUILT preview (extract.py output dir).
// Usage: KiroCrew.exe (ELECTRON_RUN_AS_NODE=1) t_pp2.js <extract dir>
// Mocks: the vault internals, the fiber runtime, Mojang (via the vault mocks), the MSA1 relay forward and Polyfrost.
const fs = require("fs"), path = require("path");
const dir = process.argv[2];
const vault = fs.readFileSync(path.join(dir, "inline", "0.js"), "utf8");
const bridge = fs.readFileSync(path.join(dir, "jvm", "js_bridge.js"), "utf8");
const tr = fs.readFileSync(path.join(dir, "jvm", "js_translator.js"), "utf8");
let fails = 0;
const ok = (n, c, x) => { console.log((c ? "ok   " : "FAIL ") + n + (c ? "" : "  " + (x === undefined ? "" : JSON.stringify(x)))); if (!c) fails++; };
const cut = (s, a, b) => { const i = s.indexOf(a); if (i < 0) throw new Error("missing " + a); const j = s.indexOf(b, i + a.length); return s.slice(i + a.length, j); };

(async () => {
  // ---------- 1. vault joinServerRaw (recipe 360) ----------
  const raw = "(function(pp2Sid,pp2Uuid){" + cut(vault, "joinServerRaw:{value:function(pp2Sid,pp2Uuid){", "},enumerable:!0,writable:!1,configurable:!1},signOut:") + "})";
  ok("360 present once", vault.split("joinServerRaw:{value:").length === 2);
  function mkVault(state) {
    const calls = [];
    const env = {
      G: (v) => Promise.resolve(v), re: (o) => Object.freeze(o), Xn: (u) => (u ? String(u).replace(/-/g, "").toLowerCase() : ""),
      m: state, ie: (...a) => calls.push(["audit", ...a]), nr: () => state.now, jr: state.jr, s: (a) => a.shift(), Y: (a, v) => a.push(v),
      $: (p, f) => Promise.resolve(p).then(f), ai: () => Promise.resolve({ ok: true }), ee: () => ({}), te: (o, k, v) => { o[k] = v; },
      ni: (url, o) => { calls.push(["direct", url, JSON.parse(o.body)]); return Promise.resolve({ status: 204, transport: "direct" }); },
      Ln: JSON.stringify, v: (s) => String(s), In: (store, k) => store[k] || "", y: state.ls,
      fi: (u, p, b) => { calls.push(["relay", u, p, JSON.parse(b)]); return Promise.resolve(state.relayReply); },
    };
    const fn = new Function(...Object.keys(env), "return " + raw)(...Object.values(env));
    return { fn, calls };
  }
  const U = "0123456789abcdef0123456789abcdef", UH = "01234567-89ab-cdef-0123-456789abcdef";
  const SID = "AbCdEfGhIjKlMnOpQrStUvWxYzAbCdEf"; // PolyPlus: 32 letters a-z A-Z
  let st = { uuid: U, relayAccount: { v: 1 }, mcAccessToken: "", jr: [], now: 1e6, ls: { "minecraft_web:relay.selected": "ws://127.0.0.1:8766/socket/" }, relayReply: { status: 200, bodyJson: "{\"joined\":true}" } };
  let V = mkVault(st);
  let r = await V.fn(SID, UH);
  ok("360 relay: ok, status 204, transport relay", r.ok === true && r.status === 204 && r.transport === "relay", r);
  ok("360 relay: sealed RPC /auth/join {serverId, raw:true, selectedProfile} to the selected relay",
    V.calls[0][0] === "relay" && V.calls[0][1] === "ws://127.0.0.1:8766/socket/" && V.calls[0][2] === "/auth/join" &&
    V.calls[0][3].serverId === SID && V.calls[0][3].raw === true && V.calls[0][3].selectedProfile === U && !("account" in V.calls[0][3]), V.calls);
  ok("360 result carries no token or account", Object.keys(r).sort().join() === "ok,status,transport", Object.keys(r));
  st.relayReply = { status: 403, bodyJson: "{\"error\":\"join_failed\",\"message\":\"Invalid session\"}" };
  r = await V.fn(SID, UH);
  ok("360 relay refusal -> ok:false, status 403", r.ok === false && r.status === 403, r);
  r = await V.fn("bad id!", UH); ok("360 bad serverId -> 400", r.status === 400 && r.ok === false, r);
  r = await V.fn(SID, "ffffffff-ffff-ffff-ffff-ffffffffffff"); ok("360 other UUID -> 403 mismatch", r.status === 403 && /mismatch/.test(r.error), r);
  st.jr.length = 0; for (let k = 0; k < 6; k++) st.jr.push(st.now);
  r = await V.fn(SID, UH); ok("360 7th join in 10 s -> 429", r.status === 429, r);
  st.jr.length = 0;
  st.ls = {}; V = mkVault(st); r = await V.fn(SID, UH); ok("360 relay account but no relay selected -> status 0 with a hint", r.ok === false && /Relays/.test(r.error), r);
  st = { uuid: U, relayAccount: null, mcAccessToken: "MC-TOKEN", jr: [], now: 1e6, ls: {} };
  V = mkVault(st); r = await V.fn(SID, UH);
  ok("360 direct session: posts sessionserver join with the raw serverId", r.ok && V.calls[0][0] === "direct" && V.calls[0][1] === "https://sessionserver.mojang.com/session/minecraft/join" && V.calls[0][2].serverId === SID && V.calls[0][2].accessToken === "MC-TOKEN", V.calls);
  st = { uuid: "", relayAccount: null, mcAccessToken: "", jr: [], now: 1e6, ls: {} };
  V = mkVault(st); r = await V.fn(SID, UH); ok("360 not signed in -> 401", r.status === 401 && !r.ok, r);

  // ---------- 2. bridge joinServer (recipe 361): retry-invoke wait ----------
  const jsrc = "(" + cut(bridge, "joinServer:Object.assign(", ",{__waits:!0})") + ")";
  const OH = { yield: 1 };
  function mkRt() {
    const rt = { _bgActiveFiber: null, _bgNativeDepth: 0, notified: [], waits: [],
      _bgYieldWait(o, ms) { this.waits.push(ms); throw OH; }, _bgNotifyObject(o, all) { this.notified.push(o); },
      makeException(cls, msg) { const e = new Error(msg); e.cls = cls; return e; } };
    return rt;
  }
  function mkJoin(rt, vaultObj) {
    globalThis.__webcraftAuthVault = vaultObj;
    return new Function("_t", "wg", "ng", "Wm", "return " + jsrc)(rt, () => {}, (r, u) => String(u), "com/mojang/");
  }
  // interpreter stand-in: call; on OH with _retryInvoke, wait for notify then retry the same call
  async function invoke(rt, fn, args) {
    for (let n = 0; n < 50; n++) {
      try { return { value: fn.apply({}, args), tries: n + 1 }; }
      catch (e) {
        if (e !== OH) return { error: e, tries: n + 1 };
        if (!rt._bgActiveFiber._retryInvoke) return { error: new Error("yield without retry"), tries: n + 1 };
        rt._bgActiveFiber._retryInvoke = false;
        await new Promise((r) => setTimeout(r, 5)); // the fiber is parked; the scheduler runs other work
      }
    }
    return { error: new Error("too many retries") };
  }
  const logs = []; const oi = console.info, ow = console.warn; console.info = (m) => logs.push(m); console.warn = (m) => logs.push(m);
  let rt = mkRt(); rt._bgActiveFiber = { id: 7 };
  let seen = null;
  let jf = mkJoin(rt, { getPublicProfile: () => ({ linked: true, uuid: UH, uuidCompact: U }), joinServerRaw: (s, u) => { seen = [s, u]; return new Promise((res) => setTimeout(() => res({ ok: true, status: 204, transport: "relay" }), 20)); } });
  let res = await invoke(rt, jf, [UH, "webcraft-protected-session:" + U, SID]);
  console.info = oi; console.warn = ow;
  ok("361 linked: completes after the vault answers (parked, then retried)", !res.error && res.tries >= 2 && rt.notified.length === 1, res);
  ok("361 passes serverId and UUID, not the token", seen && seen[0] === SID && seen[1] === UH, seen);
  ok("361 waits with _bgYieldWait (no loop), 1 s slices", rt.waits.length >= 1 && rt.waits.every((w) => w === 1e3), rt.waits);
  ok("361 logs '[PP2] session join ok (relay)' without the id", logs.some((l) => /^\[PP2\] session join ok \(relay\), serverId 32 chars$/.test(l)), logs);
  rt = mkRt(); rt._bgActiveFiber = { id: 8 };
  jf = mkJoin(rt, { getPublicProfile: () => ({ linked: true, uuid: UH }), joinServerRaw: () => Promise.resolve({ ok: false, status: 403, error: "Invalid session" }) });
  console.warn = () => {}; res = await invoke(rt, jf, [UH, "x", SID]); console.warn = ow;
  ok("361 Mojang refusal -> InvalidCredentialsException", res.error && res.error.cls === "com/mojang/authlib/exceptions/InvalidCredentialsException", res.error && res.error.cls);
  rt = mkRt(); rt._bgActiveFiber = { id: 9 };
  jf = mkJoin(rt, { getPublicProfile: () => ({ linked: false }), joinServerRaw: () => { throw new Error("must not be called"); } });
  res = await invoke(rt, jf, [UH, "x", SID]);
  ok("361 offline profile -> InvalidCredentialsException at once (desktop offline behaviour)", res.error && res.error.cls.endsWith("InvalidCredentialsException") && res.tries === 1, res.error && res.error.message);
  rt = mkRt(); rt._bgActiveFiber = null;
  jf = mkJoin(rt, { getPublicProfile: () => ({ linked: true, uuid: UH }), joinServerRaw: () => { throw new Error("must not be called"); } });
  res = await invoke(rt, jf, [UH, "x", SID]);
  ok("361 main thread -> AuthenticationUnavailableException, no wait", res.error && res.error.cls.endsWith("AuthenticationUnavailableException") && rt.waits.length === 0, res.error && res.error.message);
  rt = mkRt(); rt._bgActiveFiber = { id: 10 };
  jf = mkJoin(rt, { getPublicProfile: () => ({ linked: true, uuid: UH }), joinServerRaw: () => new Promise(() => {}) });
  try { jf(UH, "x", SID); } catch (e) { if (e !== OH) throw e; }
  rt._bgActiveFiber._pp2Join.until = Date.now() - 1;
  res = await invoke(rt, jf, [UH, "x", SID]);
  ok("361 no answer in 30 s -> AuthenticationUnavailableException 'timed out', record cleared", res.error && /timed out/.test(res.error.message) && rt._bgActiveFiber._pp2Join === null, res.error && res.error.message);
  ok("361 marked __waits and SecurityException gone", bridge.includes(",{__waits:!0}),hasJoinedServer:Yg") && !bridge.includes("Direct session joinServer blocked"));
  ok("361 um(): sentinel gains ':<uuid>' only when linked", bridge.includes('return pp2P&&pp2P.linked&&pp2P.uuidCompact?":"+pp2P.uuidCompact:""'));
  ok("362 Services.sessionService registered for both descriptors", tr.includes('Xa("net/minecraft/server/Services","sessionService()Lcom/mojang/authlib/minecraft/SessionService;",pp2Fn)') && tr.includes('sessionService()Lcom/mojang/authlib/minecraft/MinecraftSessionService;",pp2Fn)'));

  // ---------- 3. BrowserFetch -> relay forward (recipe 363) ----------
  const fsrc = "(function(pp2Url,pp2Init){" + cut(tr, "(function(pp2Url,pp2Init){", "})(net1Url,init).then(function(resp){") + "})";
  ok("363 sits inside NET1's BrowserFetch.start", tr.indexOf(fsrc.slice(1, 60)) > tr.indexOf('"webcraft/net/BrowserFetch"') && tr.indexOf('"webcraft/net/BrowserFetch"') > 0);
  function mkFetch(ls, relayUp) {
    const calls = [];
    const g = { localStorage: { getItem: (k) => (k in ls ? ls[k] : null) }, URL, btoa, atob, Response,
      console: { info: (m) => calls.push(["log", m]), warn: (m) => calls.push(["warn", m]) },
      fetch: (u, o) => { calls.push(["fetch", u, o]);
        if (u === "http://127.0.0.1:8767/fwd") {
          if (!relayUp) return Promise.reject(new TypeError("Failed to fetch"));
          const req = JSON.parse(o.body);
          const body = req.url.includes("/account/login") ? JSON.stringify({ token: "PP-API-TOKEN", expires_in: 3600 }) : "{}";
          return Promise.resolve(new Response(JSON.stringify({ status: 200, headers: { "content-type": "application/json" }, bodyB64: Buffer.from(body).toString("base64") }), { status: 200 }));
        }
        return Promise.resolve(new Response("direct", { status: 200 })); } };
    const f = new Function("globalThis", "console", "return " + fsrc)(g, g.console);
    return { f, calls };
  }
  const sel = { "minecraft_web:relay.selected": "ws://127.0.0.1:8766/socket/" };
  let F = mkFetch(sel, true);
  const hdr = new Headers({ "Content-Type": "application/json", Authorization: "Bearer PP-API-TOKEN-OLD" });
  let resp = await F.f("https://plus.polyfrost.org/account/login?username=JJsRealName&serverId=" + SID, { method: "POST", headers: hdr, body: new Uint8Array([123, 125]), credentials: "omit" });
  const fw = F.calls.find((c) => c[0] === "fetch");
  const sent = JSON.parse(fw[2].body);
  ok("363 Polyfrost API goes to the relay forward derived from the selected relay (8766 -> 8767)", fw[1] === "http://127.0.0.1:8767/fwd" && fw[2].method === "POST" && fw[2].credentials === "omit", fw[1]);
  ok("363 forward carries method, full URL, headers and body", sent.method === "POST" && sent.url.startsWith("https://plus.polyfrost.org/account/login?username=") && sent.headers.authorization === "Bearer PP-API-TOKEN-OLD" && Buffer.from(sent.bodyB64, "base64").toString() === "{}", sent);
  ok("363 Response keeps upstream status, content-type and body", resp.status === 200 && resp.headers.get("content-type") === "application/json" && (await resp.text()).includes("PP-API-TOKEN"));
  const lg = F.calls.filter((c) => c[0] === "log").map((c) => c[1]).join("|");
  ok("363 log line has no query, header or token", /\[PP2\] relay forward POST https:\/\/plus\.polyfrost\.org\/account\/login -> HTTP 200/.test(lg) && !/serverId|Bearer|TOKEN|JJsRealName/.test(lg), lg);
  F = mkFetch(sel, true); resp = await F.f("https://status.polyfrost.org/index.json", { method: "GET", headers: new Headers() });
  ok("363 hosts with CORS (status.polyfrost.org) stay on the browser fetch", F.calls[0][1] === "https://status.polyfrost.org/index.json" && (await resp.text()) === "direct");
  F = mkFetch({}, true); resp = await F.f("https://data-v2.polyfrost.org/oneclient/tos.json", { method: "GET", headers: new Headers() });
  ok("363 no relay selected -> browser fetch as before", F.calls[0][1] === "https://data-v2.polyfrost.org/oneclient/tos.json");
  F = mkFetch(sel, false); resp = await F.f("https://data-v2.polyfrost.org/oneclient/tos.json", { method: "GET", headers: new Headers() });
  ok("363 relay down -> one warning, then the browser fetch", F.calls.some((c) => c[0] === "warn") && F.calls[F.calls.length - 1][1] === "https://data-v2.polyfrost.org/oneclient/tos.json");
  F = mkFetch({ "webcraft.pp2.forward": "https://evil.example/fwd" }, true); await F.f("https://plus.polyfrost.org/x", { method: "GET", headers: new Headers() });
  ok("363 forward override must be a localhost http URL", F.calls[0][1] === "https://plus.polyfrost.org/x");

  console.log(fails ? fails + " FAIL" : "t_pp2 ALL PASS");
  process.exit(fails ? 1 : 0);
})().catch((e) => { console.log("FAIL exception " + (e && e.stack || e)); process.exit(1); });
