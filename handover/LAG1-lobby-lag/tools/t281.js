// LAG1 offline test for recipe 281 on the BUILT js_bridge.js (work\<x>-js_bridge.js). usage: node t281.js <workdir> <x11|x11L>
// Cuts the patched logger call site out of the patched bridge and the original one out of B93-11's bridge, runs both with
// the same stand-ins for the bridge's helpers, and compares what reaches the Console and the debug.log buffer.
"use strict";
const fs = require("fs"), path = require("path"), vm = require("vm");
const [dir, x] = process.argv.slice(2);
const patched = fs.readFileSync(path.join(dir, x + "-js_bridge.js"), "utf8");
const orig = fs.readFileSync(path.join(dir, "..", "..", "B93-11", x, "jvm", "js_bridge.js"), "utf8");
let fails = 0; const ok = (c, m) => { console.log((c ? "  ok   " : "  FAIL ") + m); if (!c) fails++; };
console.log("t281 " + x);
const A = '((e,t,a,r)=>{var n=t._logName||"mod",t="function"==typeof qe._l4jLine';
const END = ')(r,this,e,t)}';
const oa = orig.indexOf(A), ob = orig.indexOf(END, oa) + END.length;
const origSite = orig.slice(oa, ob - 1);
const pa = patched.indexOf("(globalThis.__webcraftDebugLog||"), pb = patched.indexOf(END, patched.indexOf('"defer":"now"]', pa)) + END.length;
const patchSite = patched.slice(pa, pb - 1);
ok(patched.split("(globalThis.__webcraftDebugLog||").length === 2 && patched.indexOf(origSite) < 0, "patched once; the original call site is gone");
ok(patched.length - orig.length > 0 && patched.slice(0, oa) === orig.slice(0, oa) && patched.slice(pb) === orig.slice(ob), "nothing else in js_bridge.js changed");

function env(search) {
  const out = { info: [], debug: [], log: [], warn: [], error: [] }, timers = [];
  const sb = { console: { info: m => out.info.push(m), debug: m => out.debug.push(m), log: m => out.log.push(m), warn: m => out.warn.push(m), error: m => out.error.push(m) },
    setTimeout: f => timers.push(f), performance: { now: () => 0 }, location: { search: search || "" },
    qe: {}, Ir: s => s, Zm: s => String(s), rg: a => a, ng: (e, o) => (o && o.toString ? o.toString() : String(o)), tt: {}, i: "mod" };
  vm.createContext(sb);
  return { out, timers, sb, run: s => vm.runInContext("(function(r,e,t){return " + s + "})", sb),
    idle() { while (timers.length) timers.shift()(); } };
}
const logger = { _logName: "blur" };
let calls = 0; const screen = { toString() { calls++; return "org.polyfrost.polyplus.client.gui.PolyPlusLobbyScreen"; } };

const o = env(), p = env();
const fo = o.run(origSite), fp = p.run(patchSite);
fo.call(logger, "info", "Lobby reveal: {}", ["Wave"]); fp.call(logger, "info", "Lobby reveal: {}", ["Wave"]);
ok(o.out.info.join() === "[mod:blur] Lobby reveal: Wave" && p.out.info.join() === o.out.info.join(), "INFO: same Console line, right away");
fo.call(logger, "warn", "w {}", [1]); fp.call(logger, "warn", "w {}", [1]);
fo.call(logger, "error", "x {}", [2]); fp.call(logger, "error", "x {}", [2]);
ok(p.out.warn.join() === o.out.warn.join() && p.out.error.join() === o.out.error.join() && p.out.warn.length === 1, "WARN/ERROR unchanged");
fo.call(logger, "debug", "onRender: {}", [screen]);
const before = calls;
fp.call(logger, "debug", "onRender: {}", [screen]); fp.call(logger, "debug", "onRenderEnd: {}", [screen]); fp.call(logger, "trace", "t {}", [3]);
ok(o.out.debug.join() === "[mod:blur] onRender: org.polyfrost.polyplus.client.gui.PolyPlusLobbyScreen", "original printed DEBUG to the Console inside the call");
ok(calls === before && p.out.debug.length === 0 && p.sb.__webcraftDebugLog.lines().length === 0, "patched: no Console line and no toString inside the call");
p.idle();
const L = p.sb.__webcraftDebugLog.lines();
ok(L.length === 3 && L[0] === o.out.debug[0] && L[1] === "[mod:blur] onRenderEnd: org.polyfrost.polyplus.client.gui.PolyPlusLobbyScreen" && L[2] === "[mod:blur] t 3", "after idle: same text, same order, in __webcraftDebugLog");
ok(p.out.debug.length === 0, "DEBUG stays out of the Console by default (Fabric: debug.log only)");
const thrower = { toString() { throw new Error("boom"); } };
fp.call(logger, "debug", "bad {}", [thrower]); p.idle();
ok(/could not be formatted: Error: boom/.test(p.sb.__webcraftDebugLog.lines()[3] || ""), "a failing toString is recorded, not thrown into the mod");
for (let k = 0; k < 6000; k++) fp.call(logger, "debug", "n {}", [k]);
ok(p.sb.__webcraftDebugLog.lines().length > 4 && p.timers.length >= 1, "a backlog past 5000 lines is formatted at once (bounded queue)");
p.idle();
ok(p.sb.__webcraftDebugLog.lines().length === 6004 && p.sb.__webcraftDebugLog.lines()[6003] === "[mod:blur] n 5999", "no line lost, order kept");
const c = env("?moddebugconsole"), fc = c.run(patchSite);
fc.call(logger, "debug", "onRender: {}", [screen]); c.idle();
ok(c.out.debug.join() === o.out.debug[0] && c.sb.__webcraftDebugLog.lines().length === 1, "?moddebugconsole also prints DEBUG to the Console");
console.log("t281 " + x + ": " + (fails ? fails + " FAIL" : "ALL PASS"));
process.exit(fails ? 1 : 0);
