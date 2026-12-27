// NET1 t280: evaluates recipe 280's inserted native (replacement minus anchor) with stand-ins for Webcraft's
// Y (native class registry), W (Java exception maker), U (runtime) and ia (auth-domain guard), and a fake fetch.
"use strict";
const fs = require("fs");
const r = JSON.parse(fs.readFileSync(process.argv[2], "utf8"))[0];
const code = r.replacement.slice(r.anchor.length);
const classes = {};
const Y = (name, def) => { classes[name] = def; };
const W = (cls, msg) => { const e = new Error(cls + ": " + msg); e.javaClass = cls; return e; };
const U = { _bgActiveFiber: null, _bgNativeDepth: 0 };
const blocked = ["sessionserver.mojang.com", "login.live.com"];
const ia = (o, where) => { const u = o._raw; if (blocked.some(d => u.includes(d))) throw W("java/lang/SecurityException", "Access to protected auth domain blocked: " + u); };
const calls = [];
let nextFetch = null;
globalThis.fetch = (url, init) => { calls.push({ url, init }); return nextFetch(url, init); };
const origConsole = console.info; console.info = () => {}; console.warn = () => {};
new Function("Y", "W", "U", "ia", code)(Y, W, U, ia);
const BF = classes["webcraft/net/BrowserFetch"].staticMethods;
let fails = 0;
const ok = (c, m) => { origConsole((c ? "ok   " : "FAIL ") + m); if (!c) fails++; };
const tick = () => new Promise(res => setTimeout(res, 5));
const jbytes = arr => { const b = new Int8Array(arr); b.__cls = "[B"; return b; };

(async () => {
  ok(BF["canBlock()Z"]() === 0, "canBlock on the main thread is 0");
  U._bgActiveFiber = {}; ok(BF["canBlock()Z"]() === 1, "canBlock on a background fiber is 1");
  U._bgNativeDepth = 1; ok(BF["canBlock()Z"]() === 0, "canBlock inside a nested native call is 0"); U._bgNativeDepth = 0;

  const S = "start(Ljava/lang/String;Ljava/lang/String;Ljava/lang/String;[B)I";
  nextFetch = () => Promise.resolve(new Response(new Uint8Array([123, 34, 118, 34, 58, 50, 125, 0xff]),
    { status: 200, statusText: "OK", headers: { "content-type": "application/json", "x-a": "1" } }));
  let id = BF[S]("GET", "https://data-v2.polyfrost.org/oneclient/tos.json", "Accept: application/json\nUser-Agent: ktor-client\n", null);
  ok(BF["state(I)I"](id) === 0, "state is 0 (pending) right after start");
  const c0 = calls[0];
  ok(c0.init.method === "GET" && c0.init.body === undefined && c0.init.credentials === "omit", "GET sends no body, no cookies");
  ok(c0.init.headers.get("accept") === "application/json", "request header Accept passed to fetch");
  for (let i = 0; i < 20 && BF["state(I)I"](id) === 0; i++) await tick();
  ok(BF["state(I)I"](id) === 1, "state is 1 after the response body arrived");
  ok(BF["status(I)I"](id) === 200, "status 200");
  ok(/content-type: application\/json/.test(BF["headers(I)Ljava/lang/String;"](id)), "response headers as name: value lines");
  const body = BF["body(I)[B"](id);
  ok(body instanceof Int8Array && body.__cls === "[B" && body.length === 8 && body[7] === -1 && body[0] === 123, "body is a Java byte[] (Int8Array, __cls [B), 0xff -> -1");
  BF["free(I)V"](id); ok(BF["state(I)I"](id) === -1, "free forgets the request");

  nextFetch = () => Promise.resolve(new Response("missing field", { status: 400 }));
  id = BF[S]("post", "https://plus.polyfrost.org/account/login?username=a&serverId=b", "Content-Type: application/json\n", jbytes([123, 125, -1]));
  const c1 = calls[1];
  ok(c1.init.method === "POST" && c1.init.body instanceof Uint8Array && c1.init.body[2] === 255, "POST body bytes go to fetch as Uint8Array (-1 -> 255)");
  ok(c1.init.headers.get("content-type") === "application/json", "Content-Type passed");
  for (let i = 0; i < 20 && BF["state(I)I"](id) === 0; i++) await tick();
  ok(BF["state(I)I"](id) === 1 && BF["status(I)I"](id) === 400, "HTTP 400 is a completed response (state 1), not an error");

  nextFetch = () => Promise.reject(new TypeError("Failed to fetch"));
  id = BF[S]("GET", "https://data-v2.polyfrost.org/oneclient/bad-mods.json", "", null);
  for (let i = 0; i < 20 && BF["state(I)I"](id) === 0; i++) await tick();
  ok(BF["state(I)I"](id) === -1 && BF["error(I)Ljava/lang/String;"](id) === "TypeError: Failed to fetch", "CORS/network refusal -> state -1 with the browser's error text");

  let threw = null;
  try { BF[S]("POST", "https://sessionserver.mojang.com/session/minecraft/join", "", null); } catch (e) { threw = e; }
  ok(threw && threw.javaClass === "java/lang/SecurityException" && calls.length === 3, "protected auth domain refused by ia() before any fetch");
  threw = null;
  try { BF[S]("GET", "file:///C:/x", "", null); } catch (e) { threw = e; }
  ok(threw && threw.javaClass === "java/net/MalformedURLException" && calls.length === 3, "non-http(s) URL refused");

  let aborted = false;
  nextFetch = (u, init) => new Promise((res, rej) => init.signal.addEventListener("abort", () => { aborted = true; rej(new DOMException("aborted", "AbortError")); }));
  id = BF[S]("GET", "https://status.polyfrost.org/index.json", "", null);
  BF["free(I)V"](id); await tick();
  ok(aborted, "free on a pending request aborts the fetch");

  origConsole(fails ? fails + " FAILED" : "t280 ALL PASS");
  process.exit(fails ? 1 : 0);
})();
