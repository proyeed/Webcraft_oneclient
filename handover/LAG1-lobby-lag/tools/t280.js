// LAG1 offline test for recipe 280 on the BUILT slot 4 (work\<x>-slot4.js). usage: node t280.js <workdir> <x11|x11L>
"use strict";
const fs = require("fs"), path = require("path"), vm = require("vm");
const [dir, x] = process.argv.slice(2);
const out = fs.readFileSync(path.join(dir, x + "-slot4.js"), "utf8");
const ANCHOR = '(()=>{"use strict";var e,d,s,l,t;"undefined"!=typeof WebGL2RenderingContext&&(d=(e=WebGL2RenderingContext.prototype).bindBufferRange';
const logger = fs.readFileSync(path.join(__dirname, "lag1-frame-logger.js"), "utf8").replace(/\r\n/g, "\n").trim();
let fails = 0; const ok = (c, m) => { console.log((c ? "  ok   " : "  FAIL ") + m); if (!c) fails++; };
console.log("t280 " + x);
const at = out.indexOf(ANCHOR);
ok(at > 0 && out.slice(0, at) === logger && out.split(ANCHOR).length === 2, "logger is the first code in slot 4, anchor kept once");

let T = 0; const raf = [], listeners = {}, intervals = [], logs = []; let poCb = null;
const canvas = { width: 1568, height: 882, clientWidth: 1568, clientHeight: 882, isConnected: true };
function GL() { this.canvas = canvas; } const RET = { sentinel: 1 };
["bindFramebuffer", "drawArrays", "drawElements", "drawArraysInstanced", "drawElementsInstanced", "drawRangeElements", "clear", "blitFramebuffer"]
  .forEach(n => { GL.prototype[n] = function () { this["n_" + n] = (this["n_" + n] || 0) + 1; this.lastArgs = Array.from(arguments); return RET; }; });
function GCC() {} GCC.prototype.getCurrentTexture = function () { return RET; };
function GQ() {} GQ.prototype.submit = function (a) { return a; };
function PO(cb) { poCb = cb; } PO.prototype.observe = function () {}; PO.supportedEntryTypes = ["long-animation-frame", "longtask"];
const win = {
  performance: { now: () => T }, devicePixelRatio: 1,
  requestAnimationFrame: cb => { raf.push(cb); return raf.length; },
  addEventListener: (n, f) => { (listeners[n] = listeners[n] || []).push(f); },
  PerformanceObserver: PO,
};
const doc = { hidden: false, getElementById: () => canvas, querySelector: () => canvas, addEventListener: () => {} };
const sb = { window: win, document: doc, WebGL2RenderingContext: GL, GPUCanvasContext: GCC, GPUQueue: GQ, Promise,
  console: { info: m => logs.push(m), warn: m => logs.push("WARN " + m), log: m => logs.push(m) }, setInterval: (f, ms) => intervals.push([f, ms]) };
vm.runInNewContext(logger, sb);
ok(!logs.some(l => /^WARN/.test(l)) && /frame-time logger on/.test(logs[0] || ""), "starts and announces itself");
ok(intervals.length === 1 && intervals[0][1] === 10000, "one 10 s interval");
const g = new GL();
ok(g.drawElements(4, 6, 5123, 0) === RET && g.lastArgs.join() === "4,6,5123,0", "wrapped drawElements passes args and return value through");
ok(new GCC().getCurrentTexture() === RET && new GQ().submit(7) === 7, "wrapped WebGPU calls pass through");
ok(win.requestAnimationFrame === win.requestAnimationFrame && raf.length === 1, "own rAF loop registered once, page rAF not replaced");

(async () => {
  // Reset counters after the setup calls above, then simulate JJ's symptom: 10 s, browser at 60 Hz, the game sends GPU work
  // every frame into an offscreen framebuffer but reaches the canvas only once a second. Input every 500 ms.
  await null; await null; intervals[0][0](); logs.length = 0;
  const FB = {};
  for (let f = 1; f <= 600; f++) {
    T = f * 1000 / 60;
    const cbs = raf.splice(0); cbs.forEach(cb => cb(T));
    if (f % 30 === 0) listeners.pointermove.forEach(h => h({ timeStamp: T + 1 }));
    T += 3;
    g.bindFramebuffer(36160, FB); g.drawElements(4, 6, 5123, 0);
    if (f % 60 === 0) { g.bindFramebuffer(36160, null); g.blitFramebuffer(0, 0, 1, 1, 0, 0, 1, 1, 16384, 9728); }
    await null; await null;
  }
  poCb({ getEntries: () => [{ duration: 120, blockingDuration: 70, scripts: [{ duration: 90, invoker: "MessagePort.onmessage" }] }] });
  T = 600 * 1000 / 60 + 1;
  intervals[0][0]();
  const m = logs[logs.length - 1] || ""; console.log("  line: " + m);
  const num = re => { const r = re.exec(m); return r ? +r[1] : NaN; };
  ok(num(/browser frames (\d+)/) === 600, "browser frames 600");
  ok(num(/canvas updates (\d+)/) === 10, "canvas updates 10 (once a second)");
  ok(num(/GPU tasks (\d+)/) === 600, "GPU tasks 600 (one per game frame)");
  ok(Math.abs(num(/canvas (\d+) ms/) - 1000) < 20, "worst canvas gap about 1000 ms");
  ok(num(/frames >50ms (\d+)/) === 0, "no browser frame gap over 50 ms");
  ok(/long frames 1 worst 120 ms \(blocking 70 ms, top script 90 ms MessagePort\.onmessage\)/.test(m), "Long Animation Frame and its top script");
  ok(num(/input->game (\d+) avg/) <= 17, "input->game under one frame");
  ok(num(/input->canvas (\d+) avg/) > 200, "input->canvas shows the 1 s canvas gap");
  ok(/canvas 1568x882 css 1568x882 dpr 1\.00; webgl2$/.test(m), "canvas size and graphics API");
  canvas.width = 784; intervals[0][0]();
  ok(/canvas 784x882 css 1568x882/.test(logs[logs.length - 1]), "a squished backing size shows up");
  console.log("t280 " + x + ": " + (fails ? fails + " FAIL" : "ALL PASS"));
  process.exit(fails ? 1 : 0);
})();
