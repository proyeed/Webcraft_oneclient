// S15 offline test of recipe 320. Usage (KiroCrew.exe as Node):
//   t320.js <recipe.json> <js_translator.js>   apply to an unpatched translator (b93-15 x15L), then test
//   t320.js --built <js_translator.js>         test an already patched translator (from a scratch build)
"use strict";
const fs = require("fs"), vm = require("vm");
let fails = 0, passes = 0;
const ok = (c, m) => { if (c) { passes++; console.log("  ok   " + m); } else { fails++; console.log("  FAIL " + m); } };
let src;
if (process.argv[2] === "--built") src = fs.readFileSync(process.argv[3], "utf8");
else {
  const rec = JSON.parse(fs.readFileSync(process.argv[2], "utf8"));
  src = fs.readFileSync(process.argv[3], "utf8");
  for (const r of rec) {
    const n = src.split(r.anchor).length - 1;
    ok(n === 1, r.id + " anchor x" + n);
    src = src.replace(r.anchor, () => r.replacement);
  }
}
// 1. the whole patched translator still parses
try { new vm.Script(src, { filename: "js_translator.js" }); ok(true, "patched translator parses"); }
catch (e) { ok(false, "patched translator parses: " + e.message); }
for (const k of ["function __s15mk(", "function __s15st(", "(globalThis.__s15||__s15mk()).trip(a)", "var __s15b=performance.now()", "T.bg+=performance.now()-__s15b", "T.adv+=e"])
  ok(src.split(k).length - 1 === 1, "present x1: " + k);

// 2. run the patched stepTrip and helpers in a harness
const h0 = src.indexOf("function __s15mk("), h1 = src.indexOf("function tu(e)");
const helpers = src.slice(h0, h1);
const s0 = src.indexOf("stepTrip(n,e,t,a,r){"), s1 = src.indexOf("},loopBudgetError(", s0);
const stepTrip = src.slice(s0, s1 + 1);
let clock = 0;
const lines = [];
const sandbox = {
  performance: { now: () => clock },
  console: { info: (s) => lines.push(String(s)), warn: (s) => lines.push("WARN " + s), log: () => {} },
  queueMicrotask, Promise, Map, Array, String, Math,
};
sandbox.globalThis = sandbox;
vm.createContext(sandbox);
vm.runInContext(helpers + "\nfunction tu(n){return [{_className:'org.example.Lobby',_methodName:'waitForPacks'},{_className:'org.example.Lobby',_methodName:'waitForPacks'},{_className:'net.minecraft.client.gui.Gui',_methodName:'lambda$buildInitialScreens$0'}]}\n" +
  "var kc={nowMs:function(){return performance.now()},stepLimitError:function(){return new Error('step')},loopBudgetError:function(){return new Error('budget')}," + stepTrip + "};globalThis.kc=kc;", sandbox);
const kc = sandbox.kc;
const meta = { cls: "org/example/Lobby", m: "waitForPacks", modId: "polyplus" };
const meta2 = { cls: "org/example/Other", m: "spin" };
function rt() {
  return { stepLimit: 0, _bgActiveFiber: null, _bgSteppingFromMain: false, _bgSteppingInSpin: false, _bgVirtualNowMs: 1000, _sleepOffsetMs: 0,
    _bgThreads: [{ done: false, wakeAtMs: 1200 }], loopBudgetMs: 1e9,
    hasBackgroundWork() { return true; },
    stepBackgroundThreads() { clock += 1; this._bgThreads[0].wakeAtMs = this._bgVirtualNowMs + 300; return 0; } };
}
(async () => {
  // task A: 16 s of one main-thread loop (plus 2 s of another), checked every 50 ms
  let r = rt(); clock = 100000; const t0 = clock; let steps = 0, lim = 0;
  while (clock - t0 < 16000) { steps += 5000; lim = kc.stepTrip(r, steps, t0, clock - t0 < 14000 ? meta : meta2, undefined); clock += 49; }
  ok(lines.length === 2, "two mark lines during the task (5 s and 15 s), got " + lines.length);
  ok(/one browser task has run 5\.\d s \(from 100\.0 s after page open\); looping now in org\.example\.Lobby\.waitForPacks \(mod polyplus\)/.test(lines[0] || ""), "5 s line names the looping method and mod");
  ok(/main-thread Java stack: org\.example\.Lobby\.waitForPacks < net\.minecraft\.client\.gui\.Gui\.lambda\$buildInitialScreens\$0/.test(lines[0] || ""), "5 s line has the deduplicated Java stack");
  ok(/has run 15\.\d s.*looping now in org\.example\.Other\.spin;/.test(lines[1] || ""), "15 s line names the second loop");
  ok(lim > steps, "stepTrip still returns a higher step limit (" + lim + " > " + steps + ")");
  ok(r._bgVirtualNowMs > 1000, "stepTrip's sleeper clock advance is unchanged (vNow " + r._bgVirtualNowMs + ")");
  await Promise.resolve();
  ok(lines.length === 3, "task end line after the task's script returns");
  const end = lines[2] || "";
  ok(/long browser task: at least 1[56]\.\d s from 100\.0 s/.test(end), "end line total: " + end.slice(0, 80));
  ok(/time by looping method: org\.example\.Lobby\.waitForPacks \(mod polyplus\) 1[34]\.\d s, org\.example\.Other\.spin [12]\.\d s/.test(end), "end line splits time by looping method");
  ok(/background threads (0\.[1-9]|[1-9]\d*\.\d) s/.test(end) && /clock moved ahead [1-9]\d*\.\d s/.test(end), "end line has background and clock-advance totals: " + end.slice(end.indexOf("(")));
  // task B: short (3 s): no line
  lines.length = 0; r = rt(); const t1 = clock;
  while (clock - t1 < 3000) { kc.stepTrip(r, 5000, t1, meta, undefined); clock += 50; }
  await Promise.resolve();
  ok(lines.length === 0, "a 3 s task prints nothing");
  // task C: loops inside a background fiber are not counted
  r = rt(); r._bgActiveFiber = {}; const t2 = clock;
  while (clock - t2 < 8000) { kc.stepTrip(r, 5000, t2, meta, undefined); clock += 50; }
  await Promise.resolve();
  ok(lines.length === 0 && sandbox.__s15.T === null, "background-fiber loops print nothing and open no task");
  // task D: a new task starts its own clock
  r = rt(); const t3 = clock;
  while (clock - t3 < 5200) { kc.stepTrip(r, 5000, t3, meta, undefined); clock += 50; }
  ok(lines.length === 1 && /has run 5\.\d s \(from /.test(lines[0]), "a later task gets its own 5 s line");
  await Promise.resolve();
  console.log(fails ? "t320 FAIL " + fails + " (" + passes + " ok)" : "t320 ALL PASS (" + passes + " checks)");
  process.exit(fails ? 1 : 0);
})();
