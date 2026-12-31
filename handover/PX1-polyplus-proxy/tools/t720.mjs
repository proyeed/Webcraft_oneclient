// PX1 offline test of recipes 720/721 cut from the PATCHED b93-32 translator and vault, run with stand-ins for the
// translator's bound names and Node's own WebSocket/fetch talking to the PX1 Worker in local workerd.
// usage: KiroCrew.exe (ELECTRON_RUN_AS_NODE=1) t720.mjs <patched translator> <patched vault> <mock port> <real port>
import fs from "node:fs";
import crypto from "node:crypto";
const [trFile, vaFile, mockPort, realPort] = process.argv.slice(2);
const tr = fs.readFileSync(trFile, "utf8"), va = fs.readFileSync(vaFile, "utf8");
const KEY = "px1-local-test-key-0123456789abcdef";
let pass = 0, fail = 0;
const ok = (c, m) => { if (c) { pass++; console.log("ok   " + m); } else { fail++; console.log("FAIL " + m); } };
const sleep = ms => new Promise(r => setTimeout(r, ms));

// --- cut px1Cfg + BrowserWs out of the patched translator
const a = tr.indexOf("function px1Cfg(){"), b = tr.indexOf('Y("webcraft/net/BrowserFetch"', a);
const wsSrc = tr.slice(a, b);
const store = new Map();
const localStorage = { getItem: k => store.has(k) ? store.get(k) : null, setItem: (k, v) => store.set(k, String(v)), removeItem: k => store.delete(k) };
const classes = {};
const Y = (name, def) => { classes[name] = def; };
const W = (cls, msg) => ({ __cls: cls, msg });
const U = { _bgActiveFiber: {}, _bgNativeDepth: 0 };
const ia = (u) => { if (/sessionserver\.mojang\.com/.test(u._raw)) throw W("java/lang/SecurityException", "Access to protected auth domain blocked"); };
const logs = [];
const g = { localStorage, WebSocket, console: { info: m => logs.push(m), warn: m => logs.push(m) } };
new Function("Y", "W", "U", "ia", "globalThis", "console", wsSrc + ";return px1Cfg")(Y, W, U, ia, g, g.console);
const px1Cfg = new Function("globalThis", wsSrc.slice(0, wsSrc.indexOf(';Y("webcraft/net/BrowserWs"')) + ";return px1Cfg")(g);
const S = classes["webcraft/net/BrowserWs"].staticMethods;
ok(!!S && typeof S["open(Ljava/lang/String;Ljava/lang/String;)I"] === "function", "720: native class webcraft/net/BrowserWs is defined with its static methods");
ok(S["canBlock()Z"].__waits === true && S["canBlock()Z"]() === 1, "canBlock() is __waits and true on a background fiber at depth 0");

// --- the proxy setting (translator px1Cfg and vault px1Socket must agree)
const vs = va.indexOf("function px1Socket(){"), ve = va.indexOf("function fi(r,s,e){", vs);
const px1Socket = new Function("In", "y", va.slice(vs, ve) + ";return px1Socket")((st, k) => st.getItem(k) || "", localStorage);
const cases = [
  ["https://webcraft-px1.jj.workers.dev/?key=" + KEY, true], ["https://webcraft-px1.jj.workers.dev?key=" + KEY, true],
  ["http://127.0.0.1:8791/?key=" + KEY, true], ["http://evil.example/?key=" + KEY, false],
  ["https://webcraft-px1.jj.workers.dev/?key=short", false], ["https://webcraft-px1.jj.workers.dev/fwd?key=" + KEY, false],
  ["javascript:alert(1)//?key=" + KEY, false], ["", false],
];
for (const [v, want] of cases) {
  store.set("webcraft.px1.proxy", v);
  const c = px1Cfg(), s = px1Socket();
  ok(!!c === want && !!s === want && (!c || (s === c.socket && c.fwd.endsWith("/fwd") && c.ws.includes("/fwd/ws?token="))),
    `setting ${JSON.stringify(v.replace(KEY, "<key>"))} -> ${want ? "accepted (" + (c && c.socket.replace(KEY, "<key>")) + ")" : "refused"}; vault and translator agree`);
}
// the hash ingest (721a) in a fake page
{
  const ing = va.slice(va.indexOf("(function(){try{var px1H="), va.indexOf("/* CR1 crash-safe Console log (recipe 370)."));
  const st2 = new Map(); let replaced = null; const ilogs = [];
  new Function("location", "localStorage", "history", "console", ing)(
    { hash: "#px1=" + encodeURIComponent("https://webcraft-px1.jj.workers.dev/?key=" + KEY) + "&x=1", pathname: "/webcraft.html", search: "" },
    { setItem: (k, v) => st2.set(k, v), removeItem: k => st2.delete(k) }, { replaceState: (a1, a2, u) => { replaced = u; } }, { info: m => ilogs.push(m) });
  ok(st2.get("webcraft.px1.proxy") === "https://webcraft-px1.jj.workers.dev/?key=" + KEY && replaced === "/webcraft.html#x=1" && !ilogs[0].includes(KEY),
    `721a: #px1=<link> is stored, removed from the address bar (${replaced}), and the key is not printed: "${ilogs[0]}"`);
}

// --- frame helpers (Ktor side): masked client frames, parse server frames
function clientFrame(op, payload, fin = true) {
  const p = Buffer.from(payload), mask = crypto.randomBytes(4), len = p.length;
  const head = len < 126 ? [((fin ? 128 : 0) | op), 128 | len] : len < 65536 ? [((fin ? 128 : 0) | op), 128 | 126, len >> 8, len & 255]
    : [((fin ? 128 : 0) | op), 128 | 127, 0, 0, 0, 0, (len >>> 24) & 255, (len >>> 16) & 255, (len >>> 8) & 255, len & 255];
  const out = Buffer.concat([Buffer.from(head), mask, Buffer.from(p.map((x, i) => x ^ mask[i & 3]))]);
  const j = new Int8Array(out.length); for (let i = 0; i < out.length; i++) j[i] = out[i] << 24 >> 24; j.__cls = "[B"; return j;
}
function serverFrames(j) {
  if (!j) return [];
  const b = Uint8Array.from(j, x => x & 255), out = []; let pos = 0;
  while (pos < b.length) {
    const op = b[pos] & 15; let len = b[pos + 1] & 127, hp = pos + 2;
    if (b[pos + 1] & 128) throw new Error("server frame must not be masked");
    if (len === 126) { len = (b[hp] << 8) | b[hp + 1]; hp += 2; } else if (len === 127) { len = 0; for (let i = 0; i < 8; i++) len = len * 256 + b[hp + i]; hp += 8; }
    out.push({ op, fin: !!(b[pos] & 128), data: Buffer.from(b.subarray(hp, hp + len)) }); pos = hp + len;
  }
  return out;
}
async function waitState(id, ms = 8000) { const t = Date.now(); while (S["state(I)I"](id) === 0 && Date.now() - t < ms) await sleep(20); return S["state(I)I"](id); }
async function recvFrames(id, n = 1, ms = 5000) { const got = [], t = Date.now(); while (got.length < n && Date.now() - t < ms) { got.push(...serverFrames(S["recv(I)[B"](id))); if (got.length < n) await sleep(20); } return got; }

// --- no proxy
store.delete("webcraft.px1.proxy");
{ const id = S["open(Ljava/lang/String;Ljava/lang/String;)I"]("wss://plus.polyfrost.org/websocket", "Authorization: Bearer x\n");
  ok(S["state(I)I"](id) === -1 && /no PX1 proxy configured/.test(S["error(I)Ljava/lang/String;"](id)), "no proxy set -> state -1 with the reason"); }
{ let e; try { S["open(Ljava/lang/String;Ljava/lang/String;)I"]("wss://sessionserver.mojang.com/x", ""); } catch (x) { e = x; }
  ok(e && e.__cls === "java/lang/SecurityException", "ia() auth-domain guard runs before anything else"); }

// --- mock Worker: full session
store.set("webcraft.px1.proxy", `http://127.0.0.1:${mockPort}/?key=${KEY}`);
{
  const id = S["open(Ljava/lang/String;Ljava/lang/String;)I"]("wss://plus.polyfrost.org/websocket", "Authorization: Bearer PP-good\nSec-WebSocket-Key: abc\nUser-Agent: ktor-client\n");
  const st = await waitState(id);
  ok(st === 1 && S["status(I)I"](id) === 101, "MOCK: handshake through the local PX1 Worker -> state 1, status 101");
  ok(logs.some(l => /\[PX1\] WebSocket wss:\/\/plus\.polyfrost\.org\/websocket -> 101/.test(l) && !l.includes(KEY)), "Console line names the target and proxy host, not the key");
  const hello = await recvFrames(id, 1);
  ok(hello[0] && hello[0].op === 1 && hello[0].fin && hello[0].data.toString() === '{"type":"hello"}', "server's first text arrives as an unmasked FIN text frame");
  S["send(I[B)V"](id, clientFrame(1, "hi there"));
  const e1 = await recvFrames(id, 1);
  ok(e1[0] && e1[0].data.toString() === "echo:hi there", "masked client text frame -> sent unmasked -> echo comes back as a text frame");
  const f1 = clientFrame(1, "part-one/", false), f2 = clientFrame(0, "part-two");
  const both = new Int8Array(f1.length + f2.length); both.set(f1, 0); both.set(f2, f1.length); both.__cls = "[B";
  S["send(I[B)V"](id, both.subarray(0, 7)); S["send(I[B)V"](id, both.subarray(7));
  const e2 = await recvFrames(id, 1);
  ok(e2[0] && e2[0].data.toString() === "echo:part-one/part-two", "a fragmented text message split across two send() calls is joined and sent once");
  const big = crypto.randomBytes(70000);
  S["send(I[B)V"](id, clientFrame(2, big));
  const e3 = await recvFrames(id, 1);
  ok(e3[0] && e3[0].op === 2 && e3[0].data.equals(big), "a 70,000-byte binary frame (64-bit length) goes both ways unchanged");
  S["send(I[B)V"](id, clientFrame(9, "pp"));
  const pong = serverFrames(S["recv(I)[B"](id));
  ok(pong[0] && pong[0].op === 10 && pong[0].data.toString() === "pp", "Ktor ping -> pong with the same payload on the local hop");
  S["send(I[B)V"](id, clientFrame(8, Buffer.concat([Buffer.from([0x03, 0xe8]), Buffer.from("bye")])));
  const cl = await recvFrames(id, 1);
  ok(cl[0] && cl[0].op === 8 && ((cl[0].data[0] << 8) | cl[0].data[1]) === 1000 && S["inboundDone(I)Z"](id) === 1, "client close 1000 -> browser close -> close frame back, inboundDone");
  S["free(I)V"](id);
}
{ const id = S["open(Ljava/lang/String;Ljava/lang/String;)I"]("wss://plus.polyfrost.org/websocket", "Authorization: Bearer wrong\n");
  const st = await waitState(id); const msg = Buffer.from(Uint8Array.from(S["message(I)[B"](id), x => x & 255)).toString();
  ok(st === -1 && S["status(I)I"](id) === 401 && msg === "Authorization header was invalid", `MOCK: upstream refusal -> state -1, status 401, message "${msg}"`); }
store.set("webcraft.px1.proxy", `http://127.0.0.1:${mockPort}/?key=${"x".repeat(34)}`);
{ const id = S["open(Ljava/lang/String;Ljava/lang/String;)I"]("wss://plus.polyfrost.org/websocket", "");
  const st = await waitState(id);
  ok(st === -1 && S["status(I)I"](id) === 0 && /not reachable|refused/.test(S["error(I)Ljava/lang/String;"](id)), "wrong proxy key -> the Worker refuses the handshake, state -1 with no upstream status"); }

// --- 363 forward with the 720 b/c patch: real Node fetch to the Worker
const f0 = tr.indexOf("(function(pp2Url,pp2Init){"), f1x = tr.indexOf("})(net1Url,init)", f0);
const fwdFn = new Function("globalThis", "px1Cfg", "console", "return " + tr.slice(f0, f1x + 2))({ fetch, localStorage, Response }, px1Cfg, { info: m => logs.push(m), warn: m => logs.push(m) });
store.set("webcraft.px1.proxy", `http://127.0.0.1:${mockPort}/?key=${KEY}`);
{ const r = await fwdFn("https://plus.polyfrost.org/account/mods", { method: "POST", headers: new Headers({ Authorization: "Bearer PP-good", "Content-Type": "application/json" }), body: new TextEncoder().encode('{"m":1}') });
  const t = await r.text();
  ok(r.status === 200 && /mock POST plus\.polyfrost\.org\/account\/mods auth=Bearer PP-good/.test(t) && /body=\{"m":1\}/.test(t), `363+720: PolyPlus POST through the PX1 /fwd -> ${r.status} "${t.slice(0, 70)}"`); }
{ const r = await fwdFn("https://status.polyfrost.org/index.json", { method: "GET" });
  ok(r.status === 200, "a host 363 does not forward (status.polyfrost.org, CORS-open) still uses the plain browser fetch"); }
store.set("webcraft.px1.proxy", `http://127.0.0.1:${realPort}/?key=${KEY}`);
{ const r = await fwdFn("https://data-v2.polyfrost.org/oneclient/tos.json", { method: "GET", headers: new Headers({ Accept: "application/json" }) });
  const j = await r.json();
  ok(r.status === 200 && j.version >= 1 && r.headers.get("content-type").startsWith("application/json"), `REAL 363+720: ToS document through the PX1 Worker -> ${r.status}, version ${j.version}`); }
console.log(`t720: ${pass} ok, ${fail} FAIL` + (fail ? "" : ", ALL PASS"));
process.exit(fail ? 1 : 0);
