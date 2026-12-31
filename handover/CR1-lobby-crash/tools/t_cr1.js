// CR1 offline test: runs cr1.js (or the copy cut from a built HTML's vault script) in a vm context with stand-ins for
// console, timers (virtual clock), localStorage, IndexedDB, document, WebGL/WebGPU, Blob/URL.
// usage: node t_cr1.js [cr1-source.js] [guard-source.js]
"use strict";
const fs = require("fs"), vm = require("vm"), path = require("path");
const SRC = fs.readFileSync(process.argv[2] || path.join(__dirname, "cr1.js"), "utf8");
const GUARD = process.argv[3] ? fs.readFileSync(process.argv[3], "utf8") : null;
let ok = 0, bad = 0;
function check(name, cond, extra) { if (cond) { ok++; console.log("ok   " + name); } else { bad++; console.log("FAIL " + name + (extra ? " :: " + extra : "")); } }

// ---------- shared "browser profile": localStorage + IndexedDB survive between sessions ----------
const LSDATA = new Map();
const IDB = new Map(); // db name -> Map(store -> Map(key -> value))

function session(opts) {
  opts = opts || {};
  let vt = 0; const timers = []; let tid = 0;
  function setTimeout_(f, ms) { const id = ++tid; timers.push({ id, at: vt + (ms || 0), f, every: 0 }); return id; }
  function setInterval_(f, ms) { const id = ++tid; timers.push({ id, at: vt + ms, f, every: ms }); return id; }
  function clear_(id) { const i = timers.findIndex(t => t.id === id); if (i >= 0) timers.splice(i, 1); }
  function advance(ms) {
    const end = vt + ms;
    for (;;) {
      timers.sort((a, b) => a.at - b.at || a.id - b.id);
      const t = timers[0]; if (!t || t.at > end) break;
      vt = t.at; if (t.every) t.at += t.every; else timers.shift();
      t.f();
    }
    vt = end;
  }
  const printed = [];
  const con = {};
  ["log", "info", "warn", "error", "debug", "trace", "dir", "table"].forEach(k => { con[k] = function () { printed.push([k, Array.from(arguments)]); return "native-" + k; }; });
  const ls = { getItem: k => LSDATA.has(k) ? LSDATA.get(k) : null, setItem: (k, v) => LSDATA.set(k, String(v)), removeItem: k => LSDATA.delete(k) };
  // IndexedDB stand-in: requests and transactions finish on the virtual clock, in creation order
  const indexedDB = {
    open(name) {
      const req = {};
      setTimeout_(() => {
        let fresh = !IDB.has(name); if (fresh) IDB.set(name, new Map());
        const stores = IDB.get(name);
        const db = {
          objectStoreNames: { contains: n => stores.has(n) },
          createObjectStore: n => { stores.set(n, new Map()); },
          transaction(names, mode) {
            const ops = []; const tx = {};
            tx.objectStore = n => ({
              put: (v, k) => ops.push(() => stores.get(n).set(k, JSON.parse(JSON.stringify(v)))),
              clear: () => ops.push(() => stores.get(n).clear()),
              getAll: () => { const r = {}; ops.push(() => { r.result = Array.from(stores.get(n).values()); }); return r; },
              get: k => { const r = {}; ops.push(() => { r.result = stores.get(n).get(k); }); return r; },
            });
            setTimeout_(() => { ops.forEach(f => f()); tx.oncomplete && tx.oncomplete(); }, 1);
            return tx;
          },
        };
        req.result = db;
        if (fresh && req.onupgradeneeded) req.onupgradeneeded();
        req.onsuccess && req.onsuccess();
      }, 1);
      return req;
    },
  };
  const listeners = {}, dlisteners = {};
  const downloads = []; const blobs = new Map(); let bid = 0;
  function el(tag) {
    const e = { tag, style: {}, children: [], appendChild(c) { this.children.push(c); c.parent = this; return c; }, remove() {},
      click() { if (tag === "a") downloads.push({ name: this.download, text: blobs.get(this.href) }); else if (this.onclick) this.onclick(); } };
    Object.defineProperty(e, "textContent", { get() { return this._t || ""; }, set(v) { this._t = v; } });
    return e;
  }
  const body = el("body");
  const document = {
    readyState: "complete", hidden: false, body, documentElement: body,
    createElement: el,
    querySelector: s => /webcraft-version/.test(s) ? { content: "26.3.3-beta.93" } : null,
    getElementById: () => null,
    addEventListener: (t, f) => (dlisteners[t] = dlisteners[t] || []).push(f),
  };
  const mem = { usedJSHeapSize: 900 * 1048576, totalJSHeapSize: 1000 * 1048576, jsHeapSizeLimit: 4096 * 1048576 };
  function GPUAdapter() {} GPUAdapter.prototype.requestDevice = function () { return Promise.resolve(opts.device || { lost: new Promise(() => {}) }); };
  function GPUDevice() {} GPUDevice.prototype.createTexture = function (d) { return new GPUTexture(); }; GPUDevice.prototype.createBuffer = function (d) { return new GPUBuffer(); };
  function GPUTexture() {} GPUTexture.prototype.destroy = function () {};
  function GPUBuffer() {} GPUBuffer.prototype.destroy = function () {};
  function GPUQueue() {} GPUQueue.prototype.writeTexture = function () {};
  function WebGL2RenderingContext() {} ["createTexture", "deleteTexture", "createBuffer", "deleteBuffer", "texImage2D", "texSubImage2D", "texStorage2D"].forEach(k => { WebGL2RenderingContext.prototype[k] = function () { return k; }; });
  const sb = {
    console: con, performance: { now: () => vt, memory: mem }, localStorage: ls, indexedDB, document,
    location: { search: opts.search || "", pathname: "/C:/Users/JJ/Desktop/Webcraft/webcraft-v31-preview-b93-21-lithium.html" },
    setTimeout: setTimeout_, setInterval: setInterval_, clearTimeout: clear_, clearInterval: clear_,
    addEventListener: (t, f) => (listeners[t] = listeners[t] || []).push(f),
    Blob: function (parts) { this.text = parts.join(""); },
    URL: { createObjectURL: b => { const u = "blob:" + (++bid); blobs.set(u, b.text); return u; }, revokeObjectURL: () => {} },
    GPUAdapter, GPUDevice, GPUTexture, GPUBuffer, GPUQueue, WebGL2RenderingContext,
    Promise, JSON, Math, Date, Object, Array, String, Error, RegExp, Map, Set, Number, Symbol, decodeURIComponent,
  };
  sb.globalThis = sb; sb.window = sb; sb.self = sb;
  vm.createContext(sb);
  vm.runInContext(SRC, sb);
  return {
    sb, printed, downloads, mem, advance, vt: () => vt,
    fire: (t, ev) => (listeners[t] || []).forEach(f => f(ev || {})),
    dfire: (t, ev) => (dlisteners[t] || []).forEach(f => f(ev || {})),
    store: n => { const s = IDB.get("webcraft-cr1-log"); return s && s.get(n) ? Array.from(s.get(n).values()).sort((a, b) => a[0] - b[0]) : []; },
  };
}
const flush = async (s, ms) => { for (let i = 0; i < 4; i++) { s.advance(ms || 600); await new Promise(r => setImmediate(r)); } };

(async () => {
  // 1. session one: start, pass-through, ring, redaction, errors, graphics, sampler
  const s1 = session();
  await flush(s1);
  check("start line printed", s1.printed.some(p => /\[CR1\] crash-safe Console log on/.test(p[1][0])));
  check("no crash warning on a first start", !s1.printed.some(p => /previous session ended/.test(String(p[1][0]))));
  const obj = { a: 1 };
  const rv = s1.sb.console.log("hello", 42, obj);
  const last = s1.printed[s1.printed.length - 1];
  check("console.log passes through (same args, same return)", rv === "native-log" && last[1][0] === "hello" && last[1][2] === obj);
  s1.sb.console.warn("[PolyPlus] reconnect failed");
  s1.sb.console.error(new Error("boom"));
  const secrets = [
    "Authorization: Bearer abcdefghijklmnopqrstuvwxyz0123456789",
    "jwt eyJhbGciOiJIUzI1NiJ9.eyJzdWIiOiIxMjM0NTY3ODkwIn0.SflKxwRJSMeKKF2QT4fwpMeJf36POk6yJV_adQssw5c",
    '{"accessToken":"secretvalue123456","name":"JJ"}',
    "session token:abcdefghijklmnopqrstuv:0123456789abcdef0123456789abcdef",
    "redirect https://login.live.com/oauth20_desktop.srf?code=M.C507_BAY.2.U.abcdef123456&lc=1033",
    "refresh_token=0.AAAAabcdefghijklmnop",
    "XBL3.0 x=1234567890;eyJzZWNyZXQiOiJ4In0abcdefghijklmnop",
    "opaque " + "EwB4A8l6BAAU" + "x".repeat(150),
  ];
  secrets.forEach(t => s1.sb.console.info(t));
  s1.sb.console.info("[26.3-web] frame 120 screen=TitleScreen overlay=- fps 2");
  s1.sb.console.info("process exit code 1, bytecode ok");
  s1.fire("error", { message: "Uncaught TypeError: x is not a function", filename: "file:///a.html", lineno: 1, colno: 2, error: { stack: "TypeError: x\n at f" } });
  s1.fire("unhandledrejection", { reason: { stack: "Error: rejected Bearer abcdefghijklmnopqrstuvwxyz" } });
  s1.fire("webglcontextlost", { statusMessage: "GPU process gone" });
  await flush(s1);
  let L = s1.store("a").map(x => x[1]).join("\n");
  check("lines reach IndexedDB store a", /hello 42 Object \{a: 1\}/.test(L) && /W \[PolyPlus\] reconnect failed/.test(L) && /E Error: boom/.test(L));
  const leaks = ["abcdefghijklmnopqrstuvwxyz0123456789", "SflKxwRJSMeKKF2QT4fwpMeJf36POk6yJV_adQssw5c", "secretvalue123456", "abcdefghijklmnopqrstuv:0123", "M.C507_BAY", "0.AAAAabcdefghijklmnop", "1234567890;eyJ", "EwB4A8l6BAAUxxxx", "rejected Bearer abcdefghijkl"];
  leaks.forEach(x => check("redacted: " + x.slice(0, 18), L.indexOf(x) < 0, (L.split("\n").find(l => l.indexOf(x) >= 0) || "").slice(0, 160)));
  check("redaction keeps normal lines", /screen=TitleScreen overlay=- fps 2/.test(L) && /process exit code 1, bytecode ok/.test(L) && /"name":"JJ"/.test(L));
  check("uncaught error recorded", /\[CR1\] uncaught error: Uncaught TypeError/.test(L));
  check("unhandled rejection recorded", /\[CR1\] unhandled rejection: Error: rejected Bearer \[REDACTED\]/.test(L));
  check("context loss logged with reason and step", s1.printed.some(p => p[0] === "error" && /WebGL context lost \(GPU process gone\).*step: screen TitleScreen/.test(p[1][0])));
  // WebGL / WebGPU counters and device.lost
  const gl = new s1.sb.WebGL2RenderingContext();
  gl.createTexture(); gl.texImage2D(0, 0, 0, 256, 256, 0, 0, 0, null); gl.texSubImage2D(0, 0, 5, 5, 16, 16, 0, 0, null);
  check("WebGL wrapper passes return value", gl.createBuffer() === "createBuffer");
  const dev = { lost: Promise.resolve({ reason: "unknown", message: "Device was lost: out of memory" }), addEventListener() {} };
  s1.sb.GPUAdapter.prototype.requestDevice = (function (o) { return o; })(s1.sb.GPUAdapter.prototype.requestDevice);
  // fresh session to have its own requestDevice returning our device
  // 2. sampler
  s1.mem.usedJSHeapSize = 3800 * 1048576; // > 80% of 4096: printed now, not only every 30 s
  await flush(s1, 5000);
  check("5 s sample printed when heap > 80%", s1.printed.some(p => /\[CR1\] \d+ s: JS heap 3800 MB used \/ 1000 total \/ 4096 limit \(93%\)/.test(String(p[1][0]))));
  L = s1.store("a").map(x => x[1]).join("\n");
  check("sample has GL counters and uploads", /GL textures \+1\/-0, buffers \+1\/-0/.test(L) && /texture uploads total 0 MB/.test(L));
  // 3. ring: 25000 more lines -> newest 20000 kept
  for (let i = 0; i < 25000; i++) { s1.sb.console.log("ring line " + i); if (i % 3000 === 2999) await flush(s1, 600); }
  await flush(s1);
  const ring = s1.store("a");
  check("ring holds exactly 20000 lines", ring.length === 20000, String(ring.length));
  const lastRing = ring.filter(x => / I ring line /.test(x[1])).pop();
  check("ring keeps the newest lines in order", lastRing && lastRing[1].endsWith("ring line 24999") && ring.every((x, i) => !i || x[0] === ring[i - 1][0] + 1), lastRing && lastRing[1]);
  // 4. pending cap when writes fall behind
  for (let i = 0; i < 9000; i++) s1.sb.console.log("burst " + i);
  check("pending lines capped at 4000 (drops counted)", s1.sb.__cr1.pend.length <= 4000 && s1.sb.__cr1.drop > 0, s1.sb.__cr1.pend.length + " / " + s1.sb.__cr1.drop);
  await flush(s1);
  s1.sb.console.log("LAST LINE OF SESSION ONE");
  await flush(s1);
  const upAtDeath = JSON.parse(LSDATA.get("webcraft.cr1.session")).up;
  // session one "dies": no pagehide

  // 5. session two: crash detected, previous log kept and downloadable
  const s2 = session({ device: dev });
  await flush(s2);
  const warn = s2.printed.find(p => p[0] === "warn" && /\[CR1\] previous session ended without a clean exit at/.test(p[1][0]));
  check("crash detected on the next start", !!warn, upAtDeath);
  check("crash line names time, step and heap", warn && new RegExp("at " + upAtDeath + " s \\(last step screen TitleScreen; page webcraft-v31-preview-b93-21-lithium.html, JS heap \\d+/4096 MB").test(warn[1][0]), warn && warn[1][0]);
  check("session two writes to the other store", s2.sb.__cr1.store === "b");
  check("red button shown", JSON.stringify(s2.sb.document.body.children.map(c => c.children.map(b => b.textContent))).indexOf("Last session ended without a clean exit") >= 0);
  s2.sb.__cr1.save("prev");
  await flush(s2);
  const d = s2.downloads[0];
  check("previous log downloads as a .log file", d && /^webcraft-console-webcraft-v31-preview-b93-21-lithium-\d{8}-\d{4}-previous\.log$/.test(d.name), d && d.name);
  check("downloaded log has session one's last line and a header", d && /LAST LINE OF SESSION ONE/.test(d.text) && /clean exit: NO/.test(d.text) && d.text.split("\n").length > 15000);
  check("downloaded log has no secrets", d && leaks.every(x => d.text.indexOf(x) < 0));
  // WebGPU device.lost in session two
  await s2.sb.GPUAdapter.prototype.requestDevice.call({});
  await new Promise(r => setImmediate(r)); await flush(s2);
  check("WebGPU device.lost logged with reason", s2.printed.some(p => p[0] === "error" && /WebGPU device lost \(reason unknown: Device was lost: out of memory\)/.test(p[1][0])));
  // clean exit
  s2.fire("pagehide", {}); await flush(s2);
  check("pagehide marks a clean exit", JSON.parse(LSDATA.get("webcraft.cr1.session")).clean === true);

  // WebAssembly memories (Memory constructor + instantiate exports) are sampled
  const wa = vm.runInContext("var __m=new WebAssembly.Memory({initial:160}); var __ok=__m instanceof WebAssembly.Memory; WebAssembly.instantiate(new Uint8Array([0,97,115,109,1,0,0,0,5,3,1,0,32,7,5,1,1,109,2,0])).then(function(r){return r.instance.exports.m.buffer.byteLength})", s2.sb);
  const waLen = await wa; s2.mem.usedJSHeapSize = 3900 * 1048576; await flush(s2, 5000);
  check("instanceof WebAssembly.Memory still true", vm.runInContext("__ok", s2.sb) === true && waLen === 2097152);
  check("sample counts WebAssembly memory (10 MB + 2 MB)", s2.printed.some(p => /WebAssembly memory 12 MB \(2\)/.test(String(p[1][0]))), (s2.printed.filter(p => /\[CR1\] \d+ s:/.test(String(p[1][0]))).pop() || [0, [""]])[1][0].slice(0, 300));
  // 6. session three: no warning after a clean exit; ?crashlog saves the previous log on its own
  const s3 = session({ search: "?crashlog" });
  await flush(s3); await flush(s3);
  check("no crash warning after a clean exit", !s3.printed.some(p => /previous session ended/.test(String(p[1][0]))));
  check("?crashlog downloads the previous session's log", (s3.downloads.length === 1 || console.log(JSON.stringify(s3.downloads.map(x=>[x.name,x.text.slice(-300)])))) && s3.downloads.length === 1 && /-previous\.log$/.test(s3.downloads[0].name) && /pagehide: clean exit/.test(s3.downloads[0].text));
  check("session three went back to store a", s3.sb.__cr1.store === "a");

  // 7. optional: the real auth guard after cr1 in the same page
  if (GUARD) {
    console.log("marker before s4: " + LSDATA.get("webcraft.cr1.session").slice(0,80) + " s3 store " + s3.sb.__cr1.store + " s2 sid " + s2.sb.__cr1.sid + " s3 sid " + s3.sb.__cr1.sid + " s3 prev " + JSON.stringify(s3.sb.__cr1.prev).slice(0,60));
    const s4 = session();
    let err = null;
    try { vm.runInContext(GUARD, s4.sb); } catch (e) { err = e; }
    if (err) console.log("skip guard integration: the guard did not start in the stand-in page (" + String(err).slice(0, 120) + ")");
    else {
      s4.sb.console.log("guard test Bearer abcdefghijklmnopqrstuvwxyzABCDEF");
      await flush(s4);
      const G4 = s4.store(s4.sb.__cr1.store).map(x => x[1]).join("\n"); console.log("s4 store " + s4.sb.__cr1.store + " lines " + s4.store(s4.sb.__cr1.store).length);
      check("guard still freezes console after cr1 (console.log not writable)", !Object.getOwnPropertyDescriptor(s4.sb.console, "log").writable);
      check("line through the guard reaches the ring scrubbed", /guard test Bearer/.test(G4) && G4.indexOf("abcdefghijklmnopqrstuvwxyzABCDEF") < 0, G4.split("\n").filter(l => /guard test/.test(l)).join(" | "));
    }
  }
  console.log((bad ? "FAILED " + bad : "ALL PASS") + " (" + ok + " ok, " + bad + " failed)");
  process.exit(bad ? 1 : 0);
})().catch(e => { console.log("FAIL exception " + (e && e.stack)); process.exit(1); });
